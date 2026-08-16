import json

from pymongo import MongoClient

from dashboard.config import load_config
from dashboard.queries import RESCUE_PROFILES, RESET, build_rescue_query

# Projection used by the dashboard and by the size comparison below.
DASHBOARD_FIELDS = {
    "_id": 0,
    "animal_id": 1,
    "name": 1,
    "animal_type": 1,
    "breed": 1,
    "color": 1,
    "sex_upon_outcome": 1,
    "age_upon_outcome": 1,
    "outcome_type": 1,
    "location_lat": 1,
    "location_long": 1,
}


def build_breed_pipeline(query):
    """Build the breed-summary pipeline used by the dashboard."""
    return [
        {"$match": query},
        {"$group": {"_id": "$breed", "count": {"$sum": 1}}},
        {"$sort": {"count": -1, "_id": 1}},
        {"$limit": 10},
    ]


def get_stats(explain_result):
    """Pull the executionStats block out of an explain result.

    A find explain keeps it at the top level. An aggregation explain can
    tuck it inside the first $cursor stage instead. Those are the two
    layouts I ran into while testing this, so I check both spots.
    """
    if "executionStats" in explain_result:
        return explain_result["executionStats"]
    for stage in explain_result.get("stages", []):
        if "$cursor" in stage and "executionStats" in stage["$cursor"]:
            return stage["$cursor"]["executionStats"]
    return None


def get_find_stages(explain_result):
    """Walk down the winning plan and collect the stage names. This is
    where COLLSCAN or IXSCAN shows up."""
    plan = explain_result.get("queryPlanner", {}).get("winningPlan", {})
    # Some plans wrap the real stages one level deeper.
    if "queryPlan" in plan:
        plan = plan["queryPlan"]
    names = []
    while plan:
        if "stage" in plan:
            stage_name = plan["stage"]
            # When a stage runs on an index, tag which one. This is what
            # proves the after runs are using the index I built.
            if "indexName" in plan:
                stage_name = stage_name + " (" + plan["indexName"] + ")"
            names.append(stage_name)
        plan = plan.get("inputStage")
    # The list comes out top down, flipping it reads in execution order.
    names.reverse()
    return names


def print_stats(stats):
    # Aggregation nReturned can come from the $cursor stage before
    # the final $limit, so this is a stage count rather than
    # the final result count.
    print("  stage returned " + str(stats["nReturned"])
          + ", docs examined " + str(stats["totalDocsExamined"])
          + ", keys examined " + str(stats["totalKeysExamined"])
          + ", " + str(stats["executionTimeMillis"]) + " ms")


def main():
    config = load_config()
    client = MongoClient(
        host=config.mongo_host,
        port=config.mongo_port,
        username=config.mongo_user,
        password=config.mongo_password,
        authSource=config.mongo_db,
        serverSelectionTimeoutMS=5000,
    )
    database = client[config.mongo_db]
    collection = database[config.mongo_collection]

    # Every query the dashboard can send. The three profiles plus Reset.
    query_names = list(RESCUE_PROFILES) + [RESET]

    for name in query_names:
        query = build_rescue_query(name)

        find_explain = database.command(
            "explain",
            {"find": config.mongo_collection, "filter": query},
            verbosity="executionStats",
        )
        stats = get_stats(find_explain)
        stages = get_find_stages(find_explain)
        print(name + " (find): " + " -> ".join(stages))
        print_stats(stats)

        agg_explain = database.command(
            "explain",
            {
                "aggregate": config.mongo_collection,
                "pipeline": build_breed_pipeline(query),
                "cursor": {},
            },
            verbosity="executionStats",
        )
        agg_stats = get_stats(agg_explain)
        if agg_stats:
            print(name + " (aggregation):")
            print_stats(agg_stats)
        else:
            print(name + " (aggregation): stats not where I expected")
        print()

    # One sample document with and without the projection.
    full_doc = collection.find_one({})
    small_doc = collection.find_one({}, DASHBOARD_FIELDS)
    print("Projection size check on one document:")
    print("  full: " + str(len(full_doc)) + " fields, "
          + str(len(json.dumps(full_doc, default=str))) + " bytes as json")
    print("  projected: " + str(len(small_doc)) + " fields, "
          + str(len(json.dumps(small_doc, default=str))) + " bytes as json")

    client.close()


if __name__ == "__main__":
    main()
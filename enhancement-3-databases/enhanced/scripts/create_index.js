// Makes the index for the rescue profile queries. Runs as root once.
//
//   docker exec -i grazioso-mongo mongosh -u root -p 'ROOT_PW' \
//     --authenticationDatabase admin aac < scripts/create_index.js
//
// Field order follows the ESR rule, equality fields first, then the
// range field last. animal_type and sex_upon_outcome are straight
// equality matches, the breed $in acts like a batch of equality
// matches, and the age bounds are the range part.

db.animals.createIndex(
  {
    animal_type: 1,
    sex_upon_outcome: 1,
    breed: 1,
    age_upon_outcome_in_weeks: 1
  },
  { name: "rescue_profile_idx" }
);

print("Indexes now on animals:");
db.animals.getIndexes().forEach(ix => printjson(ix.key));
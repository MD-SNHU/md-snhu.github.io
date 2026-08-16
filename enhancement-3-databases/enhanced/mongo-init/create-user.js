// Runs once when the MongoDB container is first created.
// Give the dashboard read access only to the aac.animals collection.
// Root remains the administrative identity for imports, indexes, and role setup.
// The find action also permits the dashboard's read-only aggregation pipeline.


db = db.getSiblingDB('aac');

db.createRole({
  role: 'animalReader',
  privileges: [
    {
      resource: { db: 'aac', collection: 'animals' },
      actions: ['find']
    }
  ],
  roles: []
});

db.createUser({
  user: 'aacuser',
  pwd: 'CHANGE_ME',
  roles: [{ role: 'animalReader', db: 'aac' }]
});
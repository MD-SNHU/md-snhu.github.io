db = db.getSiblingDB('aac');
db.createUser({
  user: 'aacuser',
  pwd: 'CHANGE_ME',
  roles: [{ role: 'readWrite', db: 'aac' }]
});
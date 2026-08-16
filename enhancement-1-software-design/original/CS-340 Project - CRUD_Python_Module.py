# Example Python Code to Insert a Document

from pymongo import MongoClient
from bson.objectid import ObjectId

class AnimalShelter(object):
    """ CRUD operations for Animal collection in MongoDB """

    # Updating for Module 5 for user auth.
    def __init__(self, username, password):
        # Initializing the MongoClient. This helps to access the MongoDB 
        # databases and collections. This is hard-wired to use the aac 
        # database, the animals collection, and the aac user.
        # 
        # You must edit the password below for your environment.
        # 
        # Connection Variables
        # 
        USER = username #'aacuser' Module 5 update to remove hardcoded username
        PASS = password #'[REDACTED]' #Updated password to use the one I set in the previous milestone / Module 5 update to remove hardcoded password
        HOST = 'localhost'
        PORT = 27017
        DB = 'aac'
        COL = 'animals'
        # 
        # Initialize Connection
        # 
        self.client = MongoClient('mongodb://%s:%s@%s:%d' % (USER,PASS,HOST,PORT))
        self.database = self.client['%s' % (DB)]
        self.collection = self.database['%s' % (COL)]

    # Create a method to return the next available record number for use in the create method
            
    # Complete this create method to implement the C in CRUD. 
    def create(self, data):
        if data is not None: 
            try:
                insert_result = self.database.animals.insert_one(data)  # data should be dictionary    
                return insert_result.acknowledged
            except Exception as e:
                # Print an error message for debugging / return False
                print("An error occurred during the insert!")
                return False
        else: 
            # data was empty
            raise Exception("Nothing to save, because data parameter is empty") 

    # Create method to implement the R in CRUD.
    def read(self, query):
        # Query document from the mongoDB and return as list
        try:
            # Using find to grab data, and converting to list before returning it
            result = list(self.database.animals.find(query))
            return result
        except Exception as e:
            # Print an error message for debugging / return empty list
            print("An error occurred during the read!")
            return []
        
        
    # Putting the U in CRUD: Here's my update code
    def update(self, query, update_values):
        
        # First need to query to see what documents need to be updated / what to update
        try:
            update_result = self.database.animals.update_many(query, {"$set": update_values}) # Using MongoDB $set so whole doc isn't replaced
            return update_result.modified_count
        except Exception as e:
            # Print an error message and return 0 for updated
            print("An error occured during the update!")
            return 0
            
        
    # Finally putting the D in CRUD: Here's my delete code
    def delete(self, query):
        # Query for the document to delete
        try:
            # Using delete_many to remove any matching documents
            delete_result = self.database.animals.delete_many(query)
            return delete_result.deleted_count
        except Exception as e:
            # Print an error message and return 0 for deleted
            print("An error occured during the delete!")
            return 0
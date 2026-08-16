# Grazioso Salvare Dashboard - Database Enhancement

This is a Python dashboard built with Dash and MongoDB for Grazioso Salvare, a fictional search-and-rescue training company. It lets a user browse Austin Animal Center shelter data and filter it for dogs that match different rescue training profiles. The results appear in a table along with a bar chart showing a breakdown of the breeds, and a map that shows where the selected dog is located.

I originally built this project for my CS-340 course at SNHU, and I used it for two of my CS-499 Capstone enhancements. The first was my Software Design and Engineering enhancement, which restructured the notebook into this package. This version is the second, my Databases enhancement.

## Enhancement Overview

The database enhancement added:

- A compound index designed around MongoDB's equality-sort-range rule, which puts the equality fields before the range field, with measured before and after query plans
- Database-side field projection, so only the fields the dashboard actually uses leave the database
- A MongoDB aggregation pipeline that counts breeds for the chart on the database side instead of in pandas
- Least-privilege database access: the dashboard connects with a read-only account and a read-only data access class to match

## Database Accounts and Least-Privilege Access

This project uses two MongoDB accounts on purpose.

**Root account** — Set up in `docker-compose.yml`. This is the admin identity. It handles the one-time setup work like importing the dataset, creating the index, and creating the dashboard's account. The dashboard itself never connects with it.

**`aacuser`** — Set up in `mongo-init/create-user.js`. This is the dashboard identity. It gets a custom role with a single privilege, `find` on the `animals` collection. The dashboard code matches it, and the `AnimalReader` class that uses it only has read operations. So the codebase and the database agree on what the dashboard is allowed to do.

## Setup

You'll need Docker and Python 3.14. Earlier Python versions would most likely work, but I haven't tested them.

All commands below are run from the `enhancement-3-databases/enhanced/` directory.

### 1. Set the MongoDB passwords

There are two placeholder passwords you need to replace with your own:

- `mongo-init/create-user.js` sets the password for `aacuser`, the account the dashboard uses. This script runs once when the MongoDB database is first initialized.
- `docker-compose.yml` sets the MongoDB root password. Again, you just need to replace the placeholder with your own.

### 2. Start MongoDB

```bash
docker compose up -d
```

Wait for Docker to pull the image it needs and to make the accounts.

### 3. Seed the database

This project was designed to use the Austin Animal Center outcomes dataset. I have included it in a file named `aac_shelter_outcomes.csv`. First, copy the CSV into the container:

```bash
docker cp aac_shelter_outcomes.csv grazioso-mongo:/tmp/aac.csv
```

Then run the import as root, since `aacuser` is read-only in this version:

```bash
docker exec -i grazioso-mongo mongoimport \
  --username root --password 'your-root-password' \
  --authenticationDatabase admin \
  --db aac --collection animals \
  --type csv --headerline --file /tmp/aac.csv
```

This will use the CSV to seed your new MongoDB database with the data you need to run my dashboard.

### 4. Create the index

The rescue profile queries use a compound index. The definition lives in `scripts/create_index.js`. Create it as root:

```bash
docker exec -i grazioso-mongo mongosh -u root -p 'your-root-password' \
  --authenticationDatabase admin aac < scripts/create_index.js
```

It prints the indexes on the collection when it's done so you can confirm that it worked.

### 5. Configure the dashboard

I have included an `.env.example` file. Make a copy of it and enter the values you want to use:

```bash
cp .env.example .env
```

You will use the `aacuser` password that you set in step 1 for the DB password. The other defaults I have set in the example match up with the Docker container you make. If you edited any of those values in `docker-compose.yml`, then update them here too.

> **Note:** The dashboard `.env` should contain the `aacuser` credentials, never the MongoDB root credentials. The `.env` file is ignored by Git and should not be committed.

### 6. Create the Python environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Running the Dashboard

```bash
python app.py
```

This will start the server hosting the dashboard locally. Open http://localhost:8050 in your browser to access it.

## Testing

You can run pytest from the project's root directory if you wish. I have included these tests inside the `tests/` folder:

```bash
pytest
```

The tests mock the MongoDB client, so they run without the database up. They cover the read-only data access class, including the fixed field projection and the aggregation pipeline, along with the query builder and configuration loading.

## Query Performance Evidence

The `scripts/` folder has a small measuring tool I wrote for this enhancement. It runs each rescue query and the breed pipeline through MongoDB's `explain()` output and prints what the database actually did, including which stages ran, how many documents were examined, and how many index keys were used. Run it from the project root:

```bash
python -m scripts.capture_explain
```

My before and after runs are saved in the `evidence/` folder.

Before the compound index, every rescue profile query ran a collection scan and examined all 10,000 documents. After creating the index, the same queries use it and only examine the matching documents:

- Water Rescue examined 17 documents
- Mountain or Wilderness Rescue examined 5 documents
- Disaster or Individual Tracking examined 4 documents

The rescue-profile breed aggregations examined 0 documents after the index was added. Since `breed` is included in the index, MongoDB was able to do that work from the index keys without reading the full documents.

Reset still runs a collection scan in both runs, which is expected since it asks for every record.

The projection also made a measurable difference: a representative document went from 17 fields and 502 bytes as JSON down to the 10 fields and 283 bytes the dashboard actually uses.

## Limitations

I have only tested this on my main development environment, Windows 11 using WSL Ubuntu.

I searched to see if I could find an updated CSV of records for this project. While I did find a newer export from the Austin Animal Center shelter, it didn't include location data, so the map wouldn't work with it. For now this project is only compatible with the curated CSV provided by SNHU.

The table's paging and text filters still happen client side. Redoing that would be way outside the scope I set for this enhancement, so the Reset view still loads the full record set into the browser. However, it's returned with a lot fewer fields per record now, so there's still a performance enhancement.

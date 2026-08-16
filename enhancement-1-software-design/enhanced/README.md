# Grazioso Salvare Dashboard

This is a Python dashboard built with Dash and MongoDB for Grazioso Salvare, a fictional search-and-rescue training company. It lets a user browse Austin Animal Center shelter data and filter it for dogs that match different rescue training profiles. The results appear in a table along with a pie chart showing a breakdown of the breeds, and a map that shows where the selected dog is located.

I originally built this project for my CS-340 course at SNHU. This version is my Software Design and Engineering enhancement for the CS-499 Capstone.

## Enhancement Overview

For this enhancement, I reworked the original single-code-cell Jupyter Notebook project into a modular Python application. The dashboard layout, database access, configuration, and query logic each live in their own module now, and the app is started from a single entry point instead of running notebook cells.

The enhancement also added:

- Environment-based configuration instead of credentials hardcoded in the source
- Input validation and error handling in the data access layer, so the dashboard can tell "no results" apart from "database down"
- Unit tests for the database module, query builder, and configuration
- Rescue profile queries moved into one shared definition instead of being copy-pasted into the callbacks
- A Docker-based MongoDB setup for the development environment

## Setup

You'll need Docker and Python 3.14. Earlier Python versions would most likely work, but I haven't tested them.

All commands below are run from the `enhancement-1-software-design/enhanced/` directory.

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

Then run the import:

```bash
docker exec -it grazioso-mongo mongoimport \
  --username aacuser --password 'your-password' \
  --authenticationDatabase aac \
  --db aac --collection animals \
  --type csv --headerline --file /tmp/aac.csv
```

This will use the CSV to seed your new MongoDB database with the data you need to run my dashboard.

### 4. Configure the dashboard

I have included an `.env.example` file. Make a copy of it and enter the values you want to use:

```bash
cp .env.example .env
```

You will use the `aacuser` password that you set in step 1 for the DB password. The other defaults I have set in the example match up with the Docker container you make. If you edited any of those values in `docker-compose.yml`, then update them here too.

The `.env` file is ignored by Git and should not be committed.

### 5. Create the Python environment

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

The tests mock the MongoDB client, so they run without the database up. They cover the data access validation and error handling, the rescue profile query builder, and the configuration loading.

## Limitations

I have only tested this on my main development environment, Windows 11 using WSL Ubuntu.

I searched to see if I could find an updated CSV of records for this project. While I did find a newer export from the Austin Animal Center shelter, it didn't include location data, so the map wouldn't work with it. For now this project is only compatible with the curated CSV provided by SNHU.

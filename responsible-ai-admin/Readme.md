# Responsible AI – Admin

[![Python](https://img.shields.io/badge/Python-3.9%20|%203.10%20|%203.11-blue)](https://www.python.org/)
[![MongoDB](https://img.shields.io/badge/MongoDB-4.0%2B-green)](https://www.mongodb.com/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

# Responsible AI – Admin

### 🚀 Developer Quick Start

This guide helps you get **Responsible AI – Admin** running locally in minutes.

---

## Prerequisites

Make sure the following are installed:

* **Python** 3.9 – 3.11
* **MongoDB** (local or remote)
* **Git**
* **pip**

Optional but recommended:

* VS Code

---

## 1️⃣ Clone the Repository

```sh
git clone <repository-url>
cd responsible-ai-admin
```

---

## 2️⃣ Set Up Virtual Environment

```sh
python -m venv venv
```

Activate it:

* **Windows**

```sh
venv\Scripts\activate
```

* **Linux / macOS**

```sh
source venv/bin/activate
```

---

## 3️⃣ Install Dependencies

```sh
cd responsible-ai-admin
pip install -r requirement/requirement.txt
```

---

## 4️⃣ Configure Environment Variables

Navigate to the config directory:

```sh
cd src/rai_admin
```

Create or update the `.env` file:

```env
# Database
DB_TYPE=mongo
DB_NAME=RAI_Admin_DB
MONGO_PATH=mongodb://localhost:<PORT_NUMBER>/

# OpenAI (if applicable)
OPENAI_MODEL=<model_name>
OPENAI_API_TYPE=<api_type>
OPENAI_API_BASE=<api_base>
OPENAI_API_KEY=<api_key>
OPENAI_API_VERSION=<api_version>

# RAG (required if RAG features are enabled)
RAG_IP=http://localhost:<PORT_NUMBER>

# CORS
allow_origin=*
allow_method=GET, POST, OPTIONS, HEAD, DELETE, PATCH, UPDATE
```

> 🔹 Replace placeholders with real values
> 🔹 For local MongoDB, ensure the port matches your MongoDB instance

---

## 5️⃣ Start the Application

Return to the `src` directory and run the app:

```sh
cd ..
python main.py
```

---

## 6️⃣ Verify the Service

Open Swagger UI in your browser:

```
http://localhost:<PORT_NUMBER>/api/v1/rai/admin/docs#/
```

If Swagger loads, the service is running successfully ✅

---

## 7️⃣ Enable Role-Based APIs (Required)

To use role-based endpoints:

* `/UpdateOpenAI`
* `/UpdateReminder`
* `/UpdateGoalPriority`
* `/getOpenAI`
* `/userRole`
* `/getRole`

### MongoDB Setup

Create a collection named **`OpenAIConfig`** and insert:

```json
[
  {
    "_id": 1697448919.0553722,
    "isOpenAI": true,
    "selfReminder": true,
    "isNemo": true,
    "role": "ROLE_ADMIN",
    "goalPriority": true
  },
  {
    "_id": 1697448919.0572698,
    "isOpenAI": true,
    "selfReminder": true,
    "isNemo": true,
    "role": "ROLE_USER",
    "goalPriority": true
  }
]
```

---

## Known Limitations

The following APIs are **not supported in the current release**:

* `/setCache`
* `/getEmbedings`
* `/clearEmbedings`
* `/deleteFile`

---

## Next Steps

* Explore APIs via Swagger UI
* Integrate with the core Responsible AI modules
* Configure deployment using Docker or Kubernetes

---

## Support

📧 **Infosys Responsible AI**
Email: **[Infosysraitoolkit@infosys.com](mailto:Infosysraitoolkit@infosys.com)**

---
# Responsible-AI-ADMIN

## Table of Contents

- [Introduction](#introduction)
- [Requirements](#requirements)
- [Installation](#installation)
- [Set Configuration Variables](#set-configuration-variables)
- [Running the Application](#running-the-application)
- [License](#license)
- [Contact](#contact)

## Introduction

It is the supporting module which is used for configuring the main module.
User can create recognizer, custom templates, configure Thresholds and map it to created account and portfolio.
 
## Requirements
1. Python 3.9 - 3.11
2. VSCode
3. Mongo DB
 
## Installation

To run the application, first we need to install Python and the necessary packages:
 
1. Install Python (version >= 3.9) from the [official website](https://www.python.org/downloads/) and ensure it is added to your system PATH.
 
2. Install MongoDB by following the instructions on the [official MongoDB website](https://docs.mongodb.com/manual/installation/).
 
3. Install `pip` if it is not already installed. You can download and install it by following the instructions on the [official pip website](https://pip.pypa.io/en/stable/installation/).

4. Clone the repository:
    ```sh
    git clone <repository-url>
    ```

5. Navigate to the `responsible-ai-admin` directory:
    ```sh
    cd responsible-ai-admin
    ```

6. Create a virtual environment:
    ```sh
    python -m venv myenv
    ```

7. Activate the virtual environment:
    - On Windows:
        ```sh
        .\myenv\Scripts\activate
         ```
 
    - On Linux/Mac:
        ```sh
        source myenv/bin/activate
        ```
8. Now go back to `responsible-ai-admin\responsible-ai-admin` to install the requirements by running the following command : 
   ```sh
     cd responsible-ai-admin
     pip install -r .\requirement\requirement.txt
     ```

## Set Configuration Variables
After installing all the required packages, configure the variables necessary to run the APIs.

1. Navigate to the `rai_admin` directory:
    ```sh
    cd src/rai_admin
    ```
2. Locate the `.env` file, which contains keys like the following:
   ```sh
      AZUREADDFILE="${azureaddfileurl}"   # [Mandatory for RAG]
      CONTAINERNAME="${containername}"    # [Mandatory for RAG]
      COLLECTIONNAME = "${collectionname}"# [Mandatory for RAG]
      AZUREBLOBNAME = `"http://localhost:[PORT NUMBER]/api/v1/azureBlob/getBlob?"`
      OPENAI_MODEL = "${openaimodel}"
      OPENAI_API_TYPE = "${apitype}"
      OPENAI_API_BASE = "${apibase}"
      OPENAI_API_KEY = "${apikey}"
      OPENAI_API_VERSION = "${apiversion}"

      DB_NAME="${dbname}"                 # [Mandatory] - Any Name : RAI_Admin_DB
      DB_USERNAME="${username}"           # [Optional] 
      DB_PWD="${password}"                # [Optional] 
      DB_IP="${ipaddress}"                # [Optional] 
      DB_PORT="${port}"                   # [Optional] 
      MONGO_PATH="mongodb://${DB_USERNAME}:${DB_PWD}@${DB_IP}:${DB_PORT}/"     # [Mandatory] MONGO_PATH = "mongodb://localhost:[PORT NUMBER]/"  - if using DB_TYPE = "mongo" locally. Also, use the port according your local
      DB_TYPE ="${dbtype}"                # [Mandatory] DB_TYPE = "mongo"
      RAG_IP="${rag_ip}"                  # [Mandatory for RAG]
      COSMOS_PATH ="${cosmos_path}"       # [Optional] - Needed if DB_TYPE = "cosmos"
   ```
   ```sh
    allow_origin = "${allow_origin}"     # allow_origin ="*"         
    To allow access to all sites, use the value *. Alternatively, you can specify a list of sites that should have access.

    allow_method = "${allow_method}"     # allow_method="GET, POST, OPTIONS, HEAD, DELETE, PATCH, UPDATE"
   ```
3. Replace the placeholders with your actual values.

4. Required File storage & Hallucination dependency running in Local
rag_ip= `http://localhost:[PORT_NUMBER]`

## Running the Application

Once we have completed all the aforementioned steps, we can start the service.

1. Navigate to the `src` directory:
    ```sh
    cd ..
    ```

2. Run `main.py` file:
    ```sh
    python main.py
     ```
3. Open the following URL in your browser:
    `http://localhost:<port>/api/v1/rai/admin/docs`

    User can also change the port which is mentioned in main.py file

NOTE : To use the following API endpoints:

            /api/v1/rai/admin/UpdateOpenAI
            /api/v1/rai/admin/UpdateReminder
            /api/v1/rai/admin/UpdateGoalPriority
            /api/v1/rai/admin/getOpenAI
            /api/v1/rai/admin/userRole
      To use getRole , need to have Authority Table with roles defined
            /api/v1/rai/admin/getRole
            
   Make the following changes :
    1.Create new collection in Db as OpenAIConfig.
    2.Dump the following json in the collection : 
   ```sh
   [{
   "_id": 1697448919.0553722,
   "isOpenAI": true,
   "selfReminder": true,
   "isNemo": true,
   "role": "ROLE_ADMIN",
   "CreatedDateTime": {
     "$date": "2023-10-16T09:35:19.055Z"
   },
   "LastUpdatedDateTime": {
     "$date": "2023-10-16T09:35:19.055Z"
   },
   "goalPriority": true
   },
   {
     "_id": 1697448919.0572698,
     "isOpenAI": true,
     "selfReminder": true,
     "isNemo": true,
     "role": "ROLE_USER",
     "CreatedDateTime": {
       "$date": "2023-10-16T09:35:19.057Z"
     },
     "LastUpdatedDateTime": {
       "$date": "2023-10-16T09:35:19.057Z"
     },
     "goalPriority": true
   }]
   ```

## License

The source code for the project is licensed under the MIT license, which you can find in the [License.md](License.md) file.

## Contact

If you have more questions or need further insights, feel free to Connect with us @ infosysraitoolkit@infosys.com 

## List of deprecated endpoints

1. /rai/admin/uploadFile
2. /rai/admin/getFiles
3. /rai/admin/setCache
4. /rai/admin/getEmbedings
5. /rai/admin/clearEmbedings
6. /rai/admin/deleteFile

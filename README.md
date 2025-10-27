# Document Analysis API

![Python](https://img.shields.io/badge/Python-3.12+-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.120-green?style=for-the-badge&logo=fastapi)
![AWS](https://img.shields.io/badge/AWS-S3-orange?style=for-the-badge&logo=amazonaws)
![Azure](https://img.shields.io/badge/Azure-AI_Services-blue?style=for-the-badge&logo=microsoftazure)

A robust FastAPI service designed to upload, analyze, and process documents. This API integrates with AWS S3 for storage, Azure Document Intelligence for layout analysis, and the Pixelixe API for dynamic figure cropping.

---

## Features

-   **Seamless File Handling**: Upload documents (PDF, PNG, JPEG) via a simple API endpoint.
-   **Cloud Storage**: Automatically stores original documents in a configured AWS S3 bucket.
-   **Intelligent Analysis**: Leverages Azure Document Intelligence to extract text, tables, and identify figures within the document.
-   **Automatic Cropping**: Detects figures and uses the Pixelixe API to crop them from the original document.
-   **Comprehensive Output**: Returns a JSON object containing the original document's URL, extracted text content, structured table data, and URLs to the newly cropped figures stored in S3.
-   **Asynchronous by Design**: Built with modern async practices for high performance.

---

## Prerequisites

Before you begin, ensure you have the following:

-   Python 3.12 or higher.
-   `uv` package manager installed (`pip install uv`).
-   An **AWS S3 bucket** with a public read access policy.
-   An **Azure Document Intelligence** subscription.
-   A **Pixelixe API key**(https://pixelixe.com/docs/image-processing/crop-image-api.html) .

---

Libraries and api's
1. AWS S3 (any object store would suffice).
2. AZURE (https://azure.microsoft.com/en-us/products/ai-services/ai-document-intelligence)
3. Pixelixe(https://pixelixe.com/api.html) 

## 🚀 Setup and Installation

Follow these steps to get your local development environment set up and running.

### Setup


1.  clone the project to your local machine.
```
git clone https://github.com/amoghar29/AutoFigureCropInAnImage.git
```
2. Install uv. 
This project uses uv for package and environment management. The pyproject.toml file contains all the necessary dependencies.
``` 
pip install uv 
```

3. Create Environment and Install Dependencies
``` 
uv sync
 ```

Run uv sync to create a virtual environment (.venv) and install the exact package versions from the uv.lock file. This is the recommended command for ensuring a consistent and reproducible environment.

3. To run the back, execute
```
 uv run uvicorn main:app 
 ```



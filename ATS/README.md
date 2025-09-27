# Applicant Tracking System (ATS)

A Python-based Applicant Tracking System to automate resume parsing, extracting candidate contact info, skills, education, and other custom fields. The system outputs a convenient summary CSV for HR or recruitment workflows.

Quick Start Guide
# Install dependencies
pip install -r requirements.txt

# Download Spacy language model
python -m spacy download en_core_web_sm

# Run the main resume processing pipeline
python main.py

# Or run the interactive Streamlit app
streamlit run app.py

# Review output CSV
open data/output/resume_skill_summary.csv

# Repo Structure

main.py / pdf2txt.py: Code entry points for running the resume processing pipeline

app.py: Streamlit application for interactive resume processing

bin/field_extraction.py: Functions to extract skills, contact info, and other fields

bin/lib.py: Utility functions including PDF conversion, schema management, and configuration loader

confs/confs.yaml.template: Template configuration file for customizing parsing parameters

data/input/example_resumes: Example resumes for testing

data/output/resume_skill_summary.csv: Output CSV containing parsed resume information

# Python Environment

This project uses external Python packages. Install them via:

pip install -r requirements.txt

# Configuration File

The program uses a YAML configuration file to set parsing parameters. You can create your config file from the template:

# Copy template to active config
cp confs/confs.yaml.template confs/confs.yaml

# Modify to match your needs
open confs/confs.yaml


# Key configuration parameters:

resume_directory: Folder containing resumes to parse

summary_output_directory: Where the parsed CSV results will be saved

data_schema_dir: Folder to store table schemas (mainly for development/debugging)

extractors: Define the skills, experience, platforms, universities, languages, hobbies, and other fields to extract from resumes

# Features

Extract candidate name, email, and phone number

Detect programming, technical, and soft skills

Identify education, experience, and platform expertise

Export a clean CSV summary for recruiters

Interactive Streamlit app for ease of use

# Contact

For questions or collaborations, feel free to reach out:

Email: subash79sugan@gmail.com
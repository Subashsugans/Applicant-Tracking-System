#!/usr/bin/env python
"""
coding=utf-8

Resume Processing Pipeline
"""
import inspect
import logging
import os
import re
import sys

import pandas as pd
import spacy

currentdir = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
parentdir = os.path.dirname(currentdir)
sys.path.insert(0, parentdir)

from bin import field_extraction
from bin import lib


# === Define known skills here ===
SKILL_KEYWORDS = ['python', 'sql', 'excel', 'c++', 'machine learning', 'data analysis',
                  'communication', 'tensorflow', 'keras', 'power bi', 'tableau']


def main():
    """
    Main execution pipeline: Extract, Transform, Load
    """
    logging.getLogger().setLevel(logging.INFO)

    # Extract data from upstream
    observations = extract()

    # Load Spacy NLP model
    nlp = spacy.load('en_core_web_sm')

    # Transform the data
    observations, nlp = transform(observations, nlp)

    # Load results
    load(observations, nlp)


def extract():
    logging.info('Begin extract')

    candidate_file_agg = []

    resume_directory = lib.get_conf('resume_directory')
    print("Resume directory:", resume_directory)  # Debug

    for root, subdirs, files in os.walk(resume_directory):
        folder_files = map(lambda x: os.path.join(root, x), files)
        candidate_file_agg.extend(folder_files)

    observations = pd.DataFrame(data=candidate_file_agg, columns=['file_path'])
    logging.info('Found {} candidate files'.format(len(observations.index)))

    observations['extension'] = observations['file_path'].apply(lambda x: os.path.splitext(x)[1])
    observations = observations[observations['extension'].isin(lib.AVAILABLE_EXTENSIONS)]
    logging.info('Subset candidate files to extensions w/ available parsers. {} files remain'.
                 format(len(observations.index)))

    observations['text'] = observations['file_path'].apply(lib.convert_pdf)

    lib.archive_dataset_schemas('extract', locals(), globals())
    logging.info('End extract')
    return observations


def transform(observations, nlp):
    """
    Transform extracted data: extract names, contact, skills, etc.
    """
    logging.info('Begin transform')

    # Candidate name extraction
    observations['candidate_name'] = observations['text'].apply(
        lambda x: field_extraction.candidate_name_extractor(x, nlp))

    # Fallback to regex if name not found
    missing_names = (observations['candidate_name'] == "NOT FOUND")
    if missing_names.any():
        observations.loc[missing_names, 'candidate_name'] = observations['text'].str.extract(
            field_extraction.NAME_REGEX, flags=re.IGNORECASE)[0]

    logging.info(f"Missing names replaced with regex: {missing_names.sum()}")

    # Contact fields
    observations['email'] = observations['text'].apply(lambda x: lib.term_match(x, field_extraction.EMAIL_REGEX))
    observations['phone'] = observations['text'].apply(lambda x: lib.term_match(x, field_extraction.PHONE_REGEX))

    logging.info(f"Emails extracted: {observations['email'].notna().sum()}")
    logging.info(f"Phone numbers extracted: {observations['phone'].notna().sum()}")

    # Skill detection
    observations['java'] = observations['text'].apply(lambda x: 'java' in x.lower())
    observations['other_skills'] = observations['text'].apply(lambda x: extract_other_skills(x))

    observations['all_skills'] = observations.apply(lambda row: ', '.join(filter(None, [
        'Java' if row['java'] else None,
        row['other_skills']
    ])), axis=1)

    lib.archive_dataset_schemas('transform', locals(), globals())
    logging.info('End transform')
    return observations, nlp


def extract_other_skills(text):
    """
    Extract other known skills from resume text using keyword matching.
    :param text: Resume content
    :return: Comma-separated string of skills
    """
    text_lower = text.lower()
    found_skills = [skill.title() for skill in SKILL_KEYWORDS if skill in text_lower]
    return ', '.join(found_skills)


def load(observations, nlp):
    """
    Load Java candidate data to a CSV file.
    """
    logging.info('Begin load')
    output_dir = lib.get_conf('summary_output_directory')
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(output_dir, 'java_summary.csv')
    logging.info('Results being output to {}'.format(output_path))

    try:
        java_candidates = observations[observations['java']]
        java_candidates.to_csv(path_or_buf=output_path, index_label='index')
        logging.info('Results saved successfully to {}'.format(output_path))
        print('Results output to {}'.format(output_path))
    except Exception as e:
        logging.error('Error occurred while saving results to {}: {}'.format(output_path, e))

    logging.info('End load')


if __name__ == '__main__':
    main()

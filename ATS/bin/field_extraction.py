import logging
import re
from gensim.utils import simple_preprocess

from bin import lib

EMAIL_REGEX = r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,4}"
PHONE_REGEX = r"\b(?:[()+\-.\s]*\+?\d[()+\-.\s]*){10,15}\b"
NAME_REGEX = r'[a-z]+(\s+[a-z]+)?'

def candidate_name_extractor(input_string, nlp):
    # Extract the first line of the input string
    first_line = input_string.strip().split('\n')[0].strip()
    if first_line:
        return first_line
    return "NOT FOUND"

def extract_fields(df):
    for extractor, items_of_interest in lib.get_conf('extractors').items():
        if extractor == 'phone':
            df[extractor] = df['text'].apply(lambda x: extract_phone_number(x))
        elif extractor == 'education':
            df[extractor] = df['text'].apply(lambda x: extract_education(x))
        else:
            df[extractor] = df['text'].apply(lambda x: extract_skills(x, extractor, items_of_interest))
    return df


def extract_phone_number(resume_text):
    # Extract phone numbers using the updated regular expression
    phone_numbers = re.findall(PHONE_REGEX, resume_text)
    formatted_phone_numbers = [tuple(number.strip("'\"") for number in phone_number) for phone_number in phone_numbers]
    return formatted_phone_numbers

def extract_education(resume_text):
    # Regular expression pattern for education
    education_pattern = r'\b(masters?|m\.?sc|m\.?s|m\.?sc\.?|master of sciences?)\b'
    # Find all matches of the pattern in the text, case insensitive
    matches = re.findall(education_pattern, resume_text, flags=re.IGNORECASE)
    # Return unique matches
    return set(matches)


def extract_skills(resume_text, extractor, items_of_interest):
    potential_skills_dict = dict()
    matched_skills = set()

    # TODO This skill input formatting could happen once per run, instead of once per observation.
    for skill_input in items_of_interest:

        # Format list inputs
        if type(skill_input) is list and len(skill_input) >= 1:
            potential_skills_dict[skill_input[0]] = skill_input

        # Format string inputs
        elif type(skill_input) is str:
            potential_skills_dict[skill_input] = [skill_input]
        else:
            logging.warn('Unknown skill listing type: {}. Please format as either a single string or a list of strings'.format(skill_input))

    for (skill_name, skill_alias_list) in potential_skills_dict.items():
         if skill_matches > 0: # type: ignore
            # Remove quotes from matched skill name before adding
            skill_name_without_quotes = skill_name.strip("'\"")
            matched_skills.add(skill_name_without_quotes)

    return matched_skills

import streamlit as st
import pandas as pd
import os
import logging
import spacy

from bin import lib, field_extraction

# Define common skills to extract
SKILL_KEYWORDS = [
    'python', 'sql', 'excel', 'c++', 'machine learning', 'deep learning',
    'data analysis', 'communication', 'tensorflow', 'keras',
    'power bi', 'tableau', 'pandas', 'numpy'
]

def extract_skills(text, skills=SKILL_KEYWORDS):
    text_lower = text.lower()
    return {skill.title(): (skill in text_lower) for skill in skills}

def extract_location(text, nlp):
    doc = nlp(text)
    locations = [ent.text for ent in doc.ents if ent.label_ == 'GPE']
    return locations[0] if locations else 'NOT FOUND'

def main():
    st.title('📄 Resume Skill & Location Extractor')

    st.sidebar.header('Configuration')
    resume_dir = st.sidebar.text_input('📂 Resume Folder Path:', '../data/input/example_resumes')
    output_dir = st.sidebar.text_input('📁 Output Folder:', '../data/output')
    process = st.sidebar.button('🚀 Process Resumes')

    if process:
        st.info('🔍 Processing resumes...')

        file_paths = []
        for root, _, files in os.walk(resume_dir):
            for file in files:
                if file.endswith(('.pdf', '.docx', '.txt')):
                    file_paths.append(os.path.join(root, file))

        if not file_paths:
            st.warning("⚠️ No supported resume files found.")
            return

        nlp = spacy.load('en_core_web_sm')
        data = []

        for file_path in file_paths:
            text = lib.convert_pdf(file_path)
            name = field_extraction.candidate_name_extractor(text, nlp)
            email = lib.term_match(text, field_extraction.EMAIL_REGEX)
            phone = lib.term_match(text, field_extraction.PHONE_REGEX)
            location = extract_location(text, nlp)

            skill_dict = extract_skills(text)
            row = {
                'File Name': os.path.basename(file_path),
                'Candidate Name': name,
                'Email': email,
                'Phone': phone,
                'Location': location
            }
            row.update(skill_dict)
            data.append(row)

        df = pd.DataFrame(data)

        # Replace True/False with ✅/❌ for skills
        skill_cols = [skill.title() for skill in SKILL_KEYWORDS]
        for skill in skill_cols:
            df[skill] = df[skill].apply(lambda x: '✅' if x else '❌')

        st.success('✅ Resumes processed!')

        st.subheader('📊 Extracted Resume Information')
        st.dataframe(df)

        # Save to CSV
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, 'resume_skill_summary.csv')
        df.to_csv(output_path, index=False)
        st.info(f'📁 Results saved to: `{output_path}`')

if __name__ == '__main__':
    logging.basicConfig(level=logging.WARNING)
    main()

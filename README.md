# NHS A&E Performance, April 2024 to March 2026

**Only 60.1% of Major A&E patients were seen within 4 hours**, against 74.4% across all departments.

**Interactive dashboard: [nhs-accident-and-emergency-performance.streamlit.app](https://nhs-accident-and-emergency-performance.streamlit.app/)**

![NHS A&E performance dashboard preview](nhs-ae-performance.webp)

## Findings

- Minor units (Type 3) reached 97.1%, which lifts the combined figure.
- 1,103,382 patients waited 12 hours or more after the decision to admit them.
- Months with more 12-hour waits had lower Major A&E performance (correlation -0.65). This is a link, not proof of cause.
- 20 trusts account for 43% of those long waits.

## Run it

    pip install -r requirements.txt
    streamlit run app.py

## Data

NHS England A&E Attendances and Emergency Admissions, 24 monthly provider files.
`data.csv` is the cleaned trust-level data with the columns the dashboard uses.

## Author

Ibinabo Adiela | ibinaboadiela@gmail.com | [LinkedIn](https://www.linkedin.com/in/ibinaboadiela) | [Portfolio](https://ibinaboadiela.vercel.app)

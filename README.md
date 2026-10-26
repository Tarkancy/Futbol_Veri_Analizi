\# FC StreamAnalytics Pro ⚽



A football analytics application built with Python and Streamlit to explore match statistics, player performance, shot locations, and expected goals (xG).



\## Overview



FC StreamAnalytics Pro is a football data analytics project that transforms match event data into interactive visualizations and performance insights. It is designed to help users explore football matches and evaluate player and team performance.



\## Features



\- \*\*Match Analysis:\*\* Explore match data from supported international tournaments.

\- \*\*Shot Maps:\*\* Visualize shot locations and examine shooting patterns.

\- \*\*Expected Goals (xG):\*\* Analyze shot quality and goal probability using geometric features and machine learning.

\- \*\*Player Analysis:\*\* Explore player performance and scouting-related insights.

\- \*\*Data Visualization:\*\* Present football statistics through an interactive dashboard.

\- \*\*Desktop Interface:\*\* Launch the Streamlit application in a dedicated desktop window using the desktop launcher.



\## Technologies



\- Python

\- Streamlit

\- Pandas and NumPy

\- StatsBomb open event data

\- Scikit-learn

\- Plotly and Matplotlib

\- PyWebView for the desktop interface



\## Project Structure



| File | Purpose |

|---|---|

| `app.py` | Main Streamlit application |

| `data\_loader.py` | Retrieves match and event data |

| `feature\_engineering.py` | Extracts shot features for xG analysis |

| `train\_xg\_model.py` | Trains the xG prediction model |

| `desktop\_app.py` | Launches the desktop interface |

| `desktop\_app.spec` | Desktop packaging configuration |

| `Baslat.bat` | Windows launcher, if included |



\## Data Source



The project uses StatsBomb open football event data through the `statsbombpy` Python package. Data availability depends on the competitions and seasons supported by the source.



\## Running the Project



The application is developed in Python and uses Streamlit. Setup instructions and the complete dependency list will be documented after the project environment is verified.



\## Machine Learning



The xG component uses shot-related features such as distance to goal and shooting angle to estimate the probability of a shot resulting in a goal.



Model results depend on the training data, feature selection, and evaluation methodology. Predictions should be interpreted as estimates rather than guarantees.



\## Project Status



This is a personal software and machine learning project developed for learning and experimentation in football analytics.



\## License



No open-source license has been selected yet.


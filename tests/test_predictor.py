import unittest
from unittest.mock import patch

import numpy as np

from models.predict import JobScamPredictor


class DummySparse:
    def __init__(self, values):
        self.values = values

    def toarray(self):
        return np.array(self.values)


class DummyVectorizer:
    def transform(self, texts):
        return DummySparse([[0.1, 0.2]])


class DummyModel:
    def predict(self, X):
        return np.array([1])

    def predict_proba(self, X):
        return np.array([[0.2, 0.8]])


class PredictorTests(unittest.TestCase):
    @patch('models.predict.search_company')
    @patch('models.predict.extract_all_features')
    @patch('models.predict.extract_entities')
    def test_predict_returns_prediction_result(self, mock_entities, mock_features, mock_search):
        mock_entities.return_value = {'company_name': 'Acme', 'job_title': 'Engineer'}
        mock_features.return_value = {
            'heuristic_score': 0.3,
            'reasons': ['Test reason'],
            'email': {'flags': {}},
            'website': {'flags': {}},
            'salary': {},
            'keywords': {'flags': {}},
            'grammar': {},
            'company': {},
            'combined_text': 'test description',
        }
        mock_search.return_value = {
            'official_website': 'https://acme.com',
            'linkedin_url': 'https://linkedin.com/company/acme',
            'description': 'Acme Inc.',
            'verification_score': 0.8,
        }

        predictor = JobScamPredictor()
        predictor._loaded = True
        predictor.model = DummyModel()
        predictor.vectorizer = DummyVectorizer()
        predictor.numeric_cols = []

        result = predictor.predict({'description': 'Need a developer role'})

        self.assertIn('trust_score', result)
        self.assertIn('risk_level', result)
        self.assertIn('detailed_explanation', result)
        self.assertIn('recommendations', result)
        self.assertEqual(result['job_data']['company_name'], 'Acme')


if __name__ == '__main__':
    unittest.main()

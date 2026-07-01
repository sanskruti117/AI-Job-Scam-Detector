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
    @patch('models.predict.extract_all_features')
    @patch('models.predict.extract_entities')
    def test_predict_returns_prediction_result(self, mock_entities, mock_features):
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

        predictor = JobScamPredictor()
        predictor._loaded = True
        predictor.model = DummyModel()
        predictor.vectorizer = DummyVectorizer()
        predictor.numeric_cols = []

        result = predictor.predict({'description': 'Need a developer role'})

        self.assertEqual(result['prediction'], 'SCAM')
        self.assertIn('confidence', result)
        self.assertIn('reasons', result)
        self.assertEqual(result['job_data']['company_name'], 'Acme')


if __name__ == '__main__':
    unittest.main()

"""
methods/promethee.py - PROMETHEE Method
Preference Ranking Organization Method for Enrichment Evaluation
"""

import numpy as np
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class PROMETHEE:
    """PROMETHEE Method Implementation"""
    
    @staticmethod
    def calculate(decision_matrix: np.ndarray,
                 weights: np.ndarray,
                 alternatives: List[str],
                 cost_benefit: List[str]) -> Dict:
        """
        PROMETHEE Method:
        1. Calculate preference degrees
        2. Calculate positive and negative flows
        3. Calculate net flow
        4. Rank by net flow
        
        Args:
            decision_matrix: MxN decision matrix (original, not normalized)
            weights: Weight vector
            alternatives: Alternative names
            cost_benefit: Cost/Benefit types
            
        Returns:
            Results dictionary
        """
        m, n = decision_matrix.shape
        decision_matrix = decision_matrix.astype(float)
        
        # Step 1: Calculate preference degrees (using linear preference)
        # Normalize differences
        max_diffs = np.zeros(n)
        for j in range(n):
            max_diffs[j] = np.max(decision_matrix[:, j]) - np.min(decision_matrix[:, j])
            if max_diffs[j] == 0:
                max_diffs[j] = 1  # Avoid division by zero
        
        # Preference matrix P[i,k] - preference of i over k
        preference_matrix = np.zeros((m, m, n))
        
        for j in range(n):
            for i in range(m):
                for k in range(m):
                    if i != k:
                        diff = decision_matrix[i, j] - decision_matrix[k, j]
                        
                        if cost_benefit[j].lower() == 'benefit':
                            if diff > 0:
                                preference_matrix[i, k, j] = diff / max_diffs[j]
                        else:  # cost
                            if diff < 0:
                                preference_matrix[i, k, j] = -diff / max_diffs[j]
                    
                    # Cap at 1
                    preference_matrix[i, k, j] = min(preference_matrix[i, k, j], 1.0)
        
        # Step 2: Calculate positive and negative flows
        positive_flows = np.zeros(m)  # outgoing flows
        negative_flows = np.zeros(m)  # incoming flows
        
        for i in range(m):
            for k in range(m):
                if i != k:
                    # Weighted preference sum
                    pref_sum = np.sum(preference_matrix[i, k] * weights)
                    positive_flows[i] += pref_sum / (m - 1)
                    
                    # Preference from k to i (incoming)
                    pref_sum_incoming = np.sum(preference_matrix[k, i] * weights)
                    negative_flows[i] += pref_sum_incoming / (m - 1)
        
        # Step 3: Calculate net flow
        net_flows = positive_flows - negative_flows
        
        # Step 4: Rank
        rankings = np.argsort(net_flows)[::-1]
        
        results = {
            'method': 'PROMETHEE (Preference Ranking Organization Method)',
            'positive_flows': [float(f) for f in positive_flows],
            'negative_flows': [float(f) for f in negative_flows],
            'net_flows': [float(f) for f in net_flows],
            'scores': [float(f) for f in net_flows],
            'rankings': [int(r+1) for r in rankings],
            'alternative_rankings': {alternatives[r]: int(i+1) for i, r in enumerate(rankings)},
            'best_alternative': alternatives[rankings[0]],
            'best_score': float(net_flows[rankings[0]]),
            'worst_alternative': alternatives[rankings[-1]],
            'worst_score': float(net_flows[rankings[-1]]),
            'calculation_steps': {
                'preference_formula': 'Linear preference (difference / max_difference)',
                'positive_flow_formula': 'Σ(preference of i over others) / (m-1)',
                'negative_flow_formula': 'Σ(preference of others over i) / (m-1)',
                'net_flow_formula': 'Positive_flow - Negative_flow',
                'detailed_calculations': []
            }
        }
        
        # Detailed steps
        for i in range(m):
            calc = {
                'alternative': alternatives[i],
                'positive_flow': float(positive_flows[i]),
                'negative_flow': float(negative_flows[i]),
                'net_flow': float(net_flows[i]),
                'ranking': int(np.where(rankings == i)[0][0] + 1)
            }
            results['calculation_steps']['detailed_calculations'].append(calc)
        
        return results


def calculate_promethee(decision_matrix: np.ndarray,
                       weights: np.ndarray,
                       alternatives: List[str],
                       cost_benefit: List[str]) -> Dict:
    """Calculate PROMETHEE method"""
    return PROMETHEE.calculate(decision_matrix, weights, alternatives, cost_benefit)


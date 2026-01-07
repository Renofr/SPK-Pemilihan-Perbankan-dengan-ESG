"""
methods/exponential.py - Exponential Comparison Method
"""

import numpy as np
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class ExponentialComparison:
    """Exponential Comparison Method Implementation"""
    
    @staticmethod
    def calculate(decision_matrix: np.ndarray,
                 weights: np.ndarray,
                 alternatives: List[str],
                 cost_benefit: List[str]) -> Dict:
        """
        Exponential Comparison Method:
        Uses exponential weighting for preference elicitation
        
        Formula: Score = Σ(w_j × e^(α×value_ij))
        where α is a sensitivity parameter
        
        Args:
            decision_matrix: MxN decision matrix
            weights: Weight vector
            alternatives: Alternative names
            cost_benefit: Cost/Benefit types
            
        Returns:
            Results dictionary
        """
        m, n = decision_matrix.shape
        decision_matrix = decision_matrix.astype(float)
        
        # Normalize first
        normalized_matrix = np.zeros_like(decision_matrix)
        for j in range(n):
            col = decision_matrix[:, j]
            col_min = np.min(col)
            col_max = np.max(col)
            col_range = col_max - col_min
            
            if col_range == 0:
                normalized_matrix[:, j] = 0.5
            else:
                if cost_benefit[j].lower() == 'benefit':
                    normalized_matrix[:, j] = (col - col_min) / col_range
                else:  # cost
                    normalized_matrix[:, j] = (col_max - col) / col_range
        
        # Apply exponential transformation with sensitivity parameter
        # Using α = 2 as default (moderate sensitivity)
        alpha = 2.0
        
        # Apply exponential
        exponential_matrix = np.exp(alpha * normalized_matrix)
        
        # Normalize exponential values to avoid overflow
        for j in range(n):
            max_exp = np.max(exponential_matrix[:, j])
            if max_exp > 0:
                exponential_matrix[:, j] = exponential_matrix[:, j] / max_exp
        
        # Apply weights and calculate scores
        weighted_matrix = exponential_matrix * weights
        scores = np.sum(weighted_matrix, axis=1)
        
        # Normalize scores to 0-100
        if np.max(scores) > 0:
            scores = 100 * scores / np.max(scores)
        
        # Rank
        rankings = np.argsort(scores)[::-1]
        
        results = {
            'method': 'Exponential Comparison',
            'sensitivity_parameter': float(alpha),
            'normalized_matrix': normalized_matrix.tolist(),
            'exponential_matrix': exponential_matrix.tolist(),
            'weighted_matrix': weighted_matrix.tolist(),
            'scores': [float(s) for s in scores],
            'rankings': [int(r+1) for r in rankings],
            'alternative_rankings': {alternatives[r]: int(i+1) for i, r in enumerate(rankings)},
            'best_alternative': alternatives[rankings[0]],
            'best_score': float(scores[rankings[0]]),
            'worst_alternative': alternatives[rankings[-1]],
            'worst_score': float(scores[rankings[-1]]),
            'calculation_steps': {
                'normalization_formula': 'Benefit: (x-min)/(max-min), Cost: (max-x)/(max-min)',
                'exponential_formula': f'e^({alpha}×normalized_value)',
                'score_formula': 'Σ(w_j × e^(α×v_ij)) normalized to 0-100',
                'step_by_step': []
            }
        }
        
        # Detailed steps
        for i in range(m):
            calculation = f"{alternatives[i]}: "
            terms = []
            for j in range(n):
                terms.append(f"{weights[j]:.4f}×{exponential_matrix[i,j]:.4f}")
            calculation += " + ".join(terms)
            calculation += f" = {scores[i]:.2f}"
            results['calculation_steps']['step_by_step'].append(calculation)
        
        return results


def calculate_exponential(decision_matrix: np.ndarray,
                         weights: np.ndarray,
                         alternatives: List[str],
                         cost_benefit: List[str]) -> Dict:
    """Calculate Exponential Comparison method"""
    return ExponentialComparison.calculate(decision_matrix, weights, alternatives, cost_benefit)


"""
methods/saw.py - Simple Additive Weighting
"""

import numpy as np
from typing import Tuple, Dict, List
import logging

logger = logging.getLogger(__name__)


class SAW:
    """Simple Additive Weighting Method"""
    
    @staticmethod
    def calculate(normalized_matrix: np.ndarray,
                 weights: np.ndarray,
                 alternatives: List[str]) -> Dict:
        """
        SAW Method: Score = Σ(w_j * r_ij)
        
        Args:
            normalized_matrix: MxN normalized decision matrix
            weights: Weight vector
            alternatives: List of alternative names
            
        Returns:
            Results dictionary with ranking and details
        """
        m, n = normalized_matrix.shape
        
        # Step 1: Calculate weighted matrix
        weighted_matrix = normalized_matrix * weights
        
        # Step 2: Calculate scores
        scores = np.sum(weighted_matrix, axis=1)
        
        # Step 3: Rank
        rankings = np.argsort(scores)[::-1]  # descending order
        
        results = {
            'method': 'SAW (Simple Additive Weighting)',
            'scores': [float(s) for s in scores],
            'rankings': [int(r+1) for r in rankings],
            'alternative_rankings': {alternatives[r]: int(i+1) for i, r in enumerate(rankings)},
            'best_alternative': alternatives[rankings[0]],
            'best_score': float(scores[rankings[0]]),
            'worst_alternative': alternatives[rankings[-1]],
            'worst_score': float(scores[rankings[-1]]),
            'calculation_steps': {
                'weighted_matrix': weighted_matrix.tolist(),
                'weights_applied': weights.tolist(),
                'formula': 'Score_i = Σ(w_j * r_ij)',
                'step_by_step': []
            }
        }
        
        # Detailed steps
        for i in range(m):
            calculation = f"{alternatives[i]}: "
            terms = []
            for j in range(n):
                terms.append(f"{weights[j]:.4f}×{normalized_matrix[i,j]:.4f}")
            calculation += " + ".join(terms)
            calculation += f" = {scores[i]:.6f}"
            results['calculation_steps']['step_by_step'].append(calculation)
        
        return results


# Standalone function for easy import
def calculate_saw(normalized_matrix: np.ndarray,
                 weights: np.ndarray,
                 alternatives: List[str]) -> Dict:
    """Calculate SAW method"""
    return SAW.calculate(normalized_matrix, weights, alternatives)


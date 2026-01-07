"""
methods/smart.py - SMART Method
Simple Multi-Attribute Rating Technique
"""

import numpy as np
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class SMART:
    """SMART Method Implementation"""
    
    @staticmethod
    def calculate(normalized_matrix: np.ndarray,
                 weights: np.ndarray,
                 alternatives: List[str],
                 cost_benefit: List[str]) -> Dict:
        """
        SMART Method:
        Similar to SAW but with preference scaling for each criterion
        
        Args:
            normalized_matrix: MxN normalized matrix
            weights: Weight vector
            alternatives: Alternative names
            cost_benefit: Cost/Benefit types
            
        Returns:
            Results dictionary
        """
        m, n = normalized_matrix.shape
        
        # Step 1: Scale values to 0-100 range (preference scaling)
        scaled_matrix = np.zeros_like(normalized_matrix)
        
        for j in range(n):
            col = normalized_matrix[:, j]
            col_min = np.min(col)
            col_max = np.max(col)
            col_range = col_max - col_min
            
            if col_range == 0:
                scaled_matrix[:, j] = 100.0
            else:
                # Scale to 0-100
                scaled_matrix[:, j] = 100 * (col - col_min) / col_range
        
        # Step 2: Apply weights and calculate scores
        weighted_matrix = scaled_matrix * weights
        scores = np.sum(weighted_matrix, axis=1)
        
        # Step 3: Rank
        rankings = np.argsort(scores)[::-1]
        
        results = {
            'method': 'SMART (Simple Multi-Attribute Rating Technique)',
            'scaled_matrix': scaled_matrix.tolist(),
            'weighted_matrix': weighted_matrix.tolist(),
            'scores': [float(s) for s in scores],
            'rankings': [int(r+1) for r in rankings],
            'alternative_rankings': {alternatives[r]: int(i+1) for i, r in enumerate(rankings)},
            'best_alternative': alternatives[rankings[0]],
            'best_score': float(scores[rankings[0]]),
            'worst_alternative': alternatives[rankings[-1]],
            'worst_score': float(scores[rankings[-1]]),
            'calculation_steps': {
                'scaling_formula': 'Preference_ij = 100 × (v_ij - min) / (max - min)',
                'score_formula': 'Score_i = Σ(w_j × Preference_ij)',
                'step_by_step': []
            }
        }
        
        # Detailed steps
        for i in range(m):
            calculation = f"{alternatives[i]}: "
            terms = []
            for j in range(n):
                terms.append(f"{weights[j]:.4f}×{scaled_matrix[i,j]:.2f}")
            calculation += " + ".join(terms)
            calculation += f" = {scores[i]:.2f}"
            results['calculation_steps']['step_by_step'].append(calculation)
        
        return results


def calculate_smart(normalized_matrix: np.ndarray,
                   weights: np.ndarray,
                   alternatives: List[str],
                   cost_benefit: List[str]) -> Dict:
    """Calculate SMART method"""
    return SMART.calculate(normalized_matrix, weights, alternatives, cost_benefit)


"""
methods/topsis.py - TOPSIS Method
Technique for Order of Preference by Similarity to Ideal Solution
"""

import numpy as np
from typing import Tuple, Dict, List
import logging

logger = logging.getLogger(__name__)


class TOPSIS:
    """TOPSIS Method Implementation"""
    
    @staticmethod
    def calculate(normalized_matrix: np.ndarray,
                 weights: np.ndarray,
                 alternatives: List[str],
                 cost_benefit: List[str]) -> Dict:
        """
        TOPSIS Method:
        1. Normalize decision matrix (already done)
        2. Calculate weighted normalized matrix
        3. Determine PIS (A+) and NIS (A-)
        4. Calculate distance from PIS and NIS
        5. Calculate closeness coefficient
        6. Rank alternatives
        
        Args:
            normalized_matrix: MxN normalized matrix
            weights: Weight vector
            alternatives: Alternative names
            cost_benefit: Cost/Benefit types
            
        Returns:
            Results dictionary
        """
        m, n = normalized_matrix.shape
        
        # Step 1: Apply weights
        weighted_matrix = normalized_matrix * weights
        
        # Step 2: Determine PIS (A+) and NIS (A-)
        pis = np.zeros(n)
        nis = np.zeros(n)
        
        for j in range(n):
            if cost_benefit[j].lower() == 'benefit':
                pis[j] = np.max(weighted_matrix[:, j])
                nis[j] = np.min(weighted_matrix[:, j])
            else:  # cost
                pis[j] = np.min(weighted_matrix[:, j])
                nis[j] = np.max(weighted_matrix[:, j])
        
        # Step 3: Calculate distances from PIS and NIS
        distance_to_pis = np.zeros(m)
        distance_to_nis = np.zeros(m)
        
        for i in range(m):
            distance_to_pis[i] = np.sqrt(np.sum((weighted_matrix[i] - pis) ** 2))
            distance_to_nis[i] = np.sqrt(np.sum((weighted_matrix[i] - nis) ** 2))
        
        # Step 4: Calculate closeness coefficient
        # Avoid division by zero
        closeness = np.zeros(m)
        for i in range(m):
            denominator = distance_to_pis[i] + distance_to_nis[i]
            if denominator > 0:
                closeness[i] = distance_to_nis[i] / denominator
            else:
                closeness[i] = 0
        
        # Step 5: Rank
        rankings = np.argsort(closeness)[::-1]
        
        results = {
            'method': 'TOPSIS (Technique for Order of Preference by Similarity to Ideal Solution)',
            'pis': [float(p) for p in pis],
            'nis': [float(n) for n in nis],
            'distance_to_pis': [float(d) for d in distance_to_pis],
            'distance_to_nis': [float(d) for d in distance_to_nis],
            'closeness_coefficient': [float(c) for c in closeness],
            'scores': [float(c) for c in closeness],
            'rankings': [int(r+1) for r in rankings],
            'alternative_rankings': {alternatives[r]: int(i+1) for i, r in enumerate(rankings)},
            'best_alternative': alternatives[rankings[0]],
            'best_score': float(closeness[rankings[0]]),
            'worst_alternative': alternatives[rankings[-1]],
            'worst_score': float(closeness[rankings[-1]]),
            'calculation_steps': {
                'weighted_matrix': weighted_matrix.tolist(),
                'pis_formula': 'max(weighted_value) for benefit, min for cost',
                'nis_formula': 'min(weighted_value) for benefit, max for cost',
                'distance_formula': 'sqrt(Σ(v_ij - ideal)²)',
                'closeness_formula': 'D_nis / (D_pis + D_nis)',
                'detailed_calculations': []
            }
        }
        
        # Detailed steps
        for i in range(m):
            calc = {
                'alternative': alternatives[i],
                'distance_to_pis': float(distance_to_pis[i]),
                'distance_to_nis': float(distance_to_nis[i]),
                'closeness': float(closeness[i]),
                'ranking': int(np.where(rankings == i)[0][0] + 1)
            }
            results['calculation_steps']['detailed_calculations'].append(calc)
        
        return results


def calculate_topsis(normalized_matrix: np.ndarray,
                    weights: np.ndarray,
                    alternatives: List[str],
                    cost_benefit: List[str]) -> Dict:
    """Calculate TOPSIS method"""
    return TOPSIS.calculate(normalized_matrix, weights, alternatives, cost_benefit)


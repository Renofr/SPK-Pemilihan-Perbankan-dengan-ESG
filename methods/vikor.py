"""
methods/vikor.py - VIKOR Method
Vise Kriterijumska Optimizacija I Kompromisno Resenje
"""

import numpy as np
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class VIKOR:
    """VIKOR Method Implementation"""
    
    @staticmethod
    def calculate(normalized_matrix: np.ndarray,
                 weights: np.ndarray,
                 alternatives: List[str],
                 cost_benefit: List[str],
                 v_param: float = 0.5) -> Dict:
        """
        VIKOR Method:
        1. Determine ideal and anti-ideal solutions
        2. Calculate S_i (group utility) and R_i (individual regret)
        3. Calculate Q_i (compromise index)
        4. Rank by Q_i
        
        Args:
            normalized_matrix: MxN normalized matrix
            weights: Weight vector
            alternatives: Alternative names
            cost_benefit: Cost/Benefit types
            v_param: Parameter v (default 0.5), weight for S vs R
            
        Returns:
            Results dictionary
        """
        m, n = normalized_matrix.shape
        
        # Step 1: Determine ideal (f+) and anti-ideal (f-) solutions
        f_plus = np.zeros(n)
        f_minus = np.zeros(n)
        
        for j in range(n):
            if cost_benefit[j].lower() == 'benefit':
                f_plus[j] = np.max(normalized_matrix[:, j])
                f_minus[j] = np.min(normalized_matrix[:, j])
            else:  # cost
                f_plus[j] = np.min(normalized_matrix[:, j])
                f_minus[j] = np.max(normalized_matrix[:, j])
        
        # Step 2: Calculate S_i and R_i
        s_i = np.zeros(m)
        r_i = np.zeros(m)
        
        for i in range(m):
            s_terms = []
            r_terms = []
            
            for j in range(n):
                # S_i: weighted sum of relative distances
                if f_plus[j] - f_minus[j] != 0:
                    s_term = weights[j] * (f_plus[j] - normalized_matrix[i, j]) / (f_plus[j] - f_minus[j])
                else:
                    s_term = 0
                s_terms.append(s_term)
                
                # R_i: maximum weighted relative distance
                if f_plus[j] - f_minus[j] != 0:
                    r_term = weights[j] * (f_plus[j] - normalized_matrix[i, j]) / (f_plus[j] - f_minus[j])
                else:
                    r_term = 0
                r_terms.append(r_term)
            
            s_i[i] = np.sum(s_terms)
            r_i[i] = np.max(r_terms)
        
        # Step 3: Calculate Q_i (compromise index)
        s_max = np.max(s_i)
        s_min = np.min(s_i)
        r_max = np.max(r_i)
        r_min = np.min(r_i)
        
        q_i = np.zeros(m)
        for i in range(m):
            s_normalized = (s_i[i] - s_min) / (s_max - s_min) if s_max != s_min else 0
            r_normalized = (r_i[i] - r_min) / (r_max - r_min) if r_max != r_min else 0
            q_i[i] = v_param * s_normalized + (1 - v_param) * r_normalized
        
        # Step 4: Rank
        rankings = np.argsort(q_i)
        
        results = {
            'method': 'VIKOR (Compromise Solution)',
            'v_parameter': float(v_param),
            'ideal_solution': [float(f) for f in f_plus],
            'anti_ideal_solution': [float(f) for f in f_minus],
            's_i_values': [float(s) for s in s_i],
            'r_i_values': [float(r) for r in r_i],
            'q_i_values': [float(q) for q in q_i],
            's_max': float(s_max),
            's_min': float(s_min),
            'r_max': float(r_max),
            'r_min': float(r_min),
            'scores': [float(q) for q in q_i],
            'rankings': [int(r+1) for r in rankings],
            'alternative_rankings': {alternatives[r]: int(i+1) for i, r in enumerate(rankings)},
            'best_alternative': alternatives[rankings[0]],
            'best_score': float(q_i[rankings[0]]),
            'worst_alternative': alternatives[rankings[-1]],
            'worst_score': float(q_i[rankings[-1]]),
            'calculation_steps': {
                'formulas': {
                    'S_i': 'Σ w_j × (f⁺ - v_ij) / (f⁺ - f⁻)',
                    'R_i': 'max[w_j × (f⁺ - v_ij) / (f⁺ - f⁻)]',
                    'Q_i': 'v × S_norm + (1-v) × R_norm'
                },
                'detailed_calculations': []
            }
        }
        
        # Detailed steps
        for i in range(m):
            calc = {
                'alternative': alternatives[i],
                'S_i': float(s_i[i]),
                'R_i': float(r_i[i]),
                'Q_i': float(q_i[i]),
                'ranking': int(np.where(rankings == i)[0][0] + 1)
            }
            results['calculation_steps']['detailed_calculations'].append(calc)
        
        return results


def calculate_vikor(normalized_matrix: np.ndarray,
                   weights: np.ndarray,
                   alternatives: List[str],
                   cost_benefit: List[str],
                   v_param: float = 0.5) -> Dict:
    """Calculate VIKOR method"""
    return VIKOR.calculate(normalized_matrix, weights, alternatives, cost_benefit, v_param)


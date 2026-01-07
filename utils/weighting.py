"""
utils/weighting.py
Weighting methods for DSS
- Manual Weight Input
- Entropy Method
- AHP (Analytic Hierarchy Process) - simplified
"""

import numpy as np
from typing import Tuple, List, Dict
import logging

logger = logging.getLogger(__name__)


class WeightingEngine:
    """Handles all weighting methods"""
    
    @staticmethod
    def manual_weights(num_criteria: int, 
                      weights: List[float]) -> Tuple[np.ndarray, dict]:
        """
        Manual weight input
        User directly provides weights for each criterion
        
        Args:
            num_criteria: Number of criteria
            weights: List of weights provided by user
            
        Returns:
            Normalized weight vector and details
        """
        weights_array = np.array(weights, dtype=float)
        
        # Validate
        if len(weights_array) != num_criteria:
            raise ValueError(f"Expected {num_criteria} weights, got {len(weights_array)}")
        
        if np.sum(weights_array) <= 0:
            raise ValueError("Sum of weights must be positive")
        
        # Normalize to sum to 1
        normalized_weights = weights_array / np.sum(weights_array)
        
        details = {
            'method': 'Manual Weight Input',
            'original_weights': [float(w) for w in weights_array],
            'sum_original': float(np.sum(weights_array)),
            'normalized_weights': [float(w) for w in normalized_weights],
            'normalization_formula': 'w_i / Σw_i'
        }
        
        return normalized_weights, details
    
    
    @staticmethod
    def entropy_method(decision_matrix: np.ndarray) -> Tuple[np.ndarray, dict]:
        """
        Entropy Method for Weight Calculation
        Uses information entropy to determine weights based on data variability
        
        Formula:
        1. p_ij = x_ij / Σx_ij (normalized column sum)
        2. e_j = -k * Σ(p_ij * ln(p_ij)) where k = 1/ln(m)
        3. d_j = 1 - e_j (divergence)
        4. w_j = d_j / Σd_j
        
        Args:
            decision_matrix: MxN matrix (M alternatives, N criteria)
            
        Returns:
            Weight vector and calculation details
        """
        m, n = decision_matrix.shape
        decision_matrix = decision_matrix.astype(float)
        
        details = {
            'method': 'Entropy Method',
            'steps': [],
            'criteria_calculations': {}
        }
        
        weights = np.zeros(n)
        k = 1 / np.log(m) if m > 1 else 1
        
        for j in range(n):
            col = decision_matrix[:, j]
            col_sum = np.sum(col)
            
            # Step 1: Calculate p_ij
            p_ij = col / col_sum if col_sum > 0 else col
            
            # Remove zeros for log calculation
            p_ij_safe = np.where(p_ij > 0, p_ij, 1)
            
            # Step 2: Calculate entropy e_j
            entropy = -k * np.sum(p_ij_safe * np.log(p_ij_safe + 1e-10))
            
            # Step 3: Calculate divergence d_j
            divergence = 1 - entropy
            
            details['criteria_calculations'][f'Criterion {j+1}'] = {
                'k_constant': float(k),
                'column_sum': float(col_sum),
                'entropy': float(entropy),
                'divergence': float(divergence),
                'p_ij_values': [float(p) for p in p_ij]
            }
            
            weights[j] = divergence
        
        # Normalize weights to sum to 1
        weights_sum = np.sum(weights)
        if weights_sum > 0:
            normalized_weights = weights / weights_sum
        else:
            normalized_weights = np.ones(n) / n
        
        details['weight_sum'] = float(weights_sum)
        details['normalized_weights'] = [float(w) for w in normalized_weights]
        
        return normalized_weights, details
    
    
    @staticmethod
    def ahp_weights(pairwise_matrix: np.ndarray) -> Tuple[np.ndarray, dict]:
        """
        Simplified AHP (Analytic Hierarchy Process) Weight Calculation
        Uses pairwise comparison matrix
        
        Formula:
        1. Normalize pairwise matrix by column: a_ij_norm = a_ij / Σa_ij
        2. Calculate weights as row averages of normalized matrix
        3. Calculate Consistency Ratio (optional)
        
        Args:
            pairwise_matrix: NxN pairwise comparison matrix
            
        Returns:
            Weight vector and calculation details
        """
        n = pairwise_matrix.shape[0]
        pairwise_matrix = pairwise_matrix.astype(float)
        
        details = {
            'method': 'AHP (Simplified)',
            'steps': [],
            'pairwise_matrix': pairwise_matrix.tolist(),
            'criteria_calculations': {}
        }
        
        # Step 1: Normalize columns
        column_sums = np.sum(pairwise_matrix, axis=0)
        normalized_matrix = pairwise_matrix / column_sums
        
        details['column_sums'] = [float(cs) for cs in column_sums]
        details['normalized_matrix'] = normalized_matrix.tolist()
        
        # Step 2: Calculate weights (row averages)
        weights = np.mean(normalized_matrix, axis=1)
        
        # Step 3: Calculate lambda_max (for consistency check)
        weighted_sum = np.dot(pairwise_matrix, weights)
        lambda_max = np.mean(weighted_sum / weights)
        
        # Step 4: Calculate Consistency Index and Ratio (optional)
        # RI values for different matrix sizes
        ri_values = {1: 0, 2: 0, 3: 0.58, 4: 0.90, 5: 1.12, 
                    6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45}
        
        if n >= 3:
            ci = (lambda_max - n) / (n - 1)
            ri = ri_values.get(n, 1.45)
            cr = ci / ri if ri > 0 else 0
        else:
            ci = 0
            cr = 0
        
        details['lambda_max'] = float(lambda_max)
        details['consistency_index'] = float(ci)
        details['consistency_ratio'] = float(cr)
        details['consistency_ok'] = cr < 0.1  # CR should be < 0.1
        details['weights'] = [float(w) for w in weights]
        
        return weights, details
    
    
    @staticmethod
    def apply_weighting(method: str,
                       num_criteria: int,
                       decision_matrix: np.ndarray = None,
                       weights: List[float] = None,
                       pairwise_matrix: np.ndarray = None) -> Tuple[np.ndarray, dict]:
        """
        Apply selected weighting method
        
        Args:
            method: 'manual', 'entropy', or 'ahp'
            num_criteria: Number of criteria
            decision_matrix: Required for entropy method
            weights: Required for manual method
            pairwise_matrix: Required for AHP method
            
        Returns:
            Weight vector and details
        """
        if method.lower() == 'manual':
            if weights is None:
                raise ValueError("Weights required for manual method")
            return WeightingEngine.manual_weights(num_criteria, weights)
        
        elif method.lower() == 'entropy':
            if decision_matrix is None:
                raise ValueError("Decision matrix required for entropy method")
            return WeightingEngine.entropy_method(decision_matrix)
        
        elif method.lower() == 'ahp':
            if pairwise_matrix is None:
                raise ValueError("Pairwise matrix required for AHP method")
            return WeightingEngine.ahp_weights(pairwise_matrix)
        
        else:
            raise ValueError(f"Unknown weighting method: {method}")


"""
utils/normalization.py
Normalization methods for DSS
- Min-Max Normalization
- Linear Sum (Vector Normalization)
- Vector Normalization
"""

import numpy as np
from typing import Tuple, List
import logging

logger = logging.getLogger(__name__)


class NormalizationEngine:
    """Handles all normalization methods"""
    @staticmethod
    def classic_normalization_saw(decision_matrix: np.ndarray, 
                             cost_benefit: List[str]) -> Tuple[np.ndarray, dict]:
        normalized = decision_matrix.copy().astype(float)
        details = {
            'method': 'Classic Normalization',
            'steps': [],
            'criteria_calculations': {}
        }
        for j in range(decision_matrix.shape[1]):
            col = decision_matrix[:, j]
            max_val = np.max(col)
            min_val = np.min(col)
            if cost_benefit[j].lower() == 'benefit':
                # r = x / max
                normalized[:, j] = col / max_val if max_val != 0 else 0
            else:  # cost
                # r = min / x
                normalized[:, j] = min_val / col
                normalized[:, j][col == 0] = 0  # avoid division by zero
        return normalized, details
    
    
    @staticmethod
    def min_max_normalization(decision_matrix: np.ndarray, 
                             cost_benefit: List[str]) -> Tuple[np.ndarray, dict]:
        """
        Min-Max Normalization
        For benefit criteria: (x - min) / (max - min)
        For cost criteria: (max - x) / (max - min)
        
        Args:
            decision_matrix: MxN matrix (M alternatives, N criteria)
            cost_benefit: List of 'benefit' or 'cost' for each criterion
            
        Returns:
            Normalized matrix and calculation details
        """
        normalized = decision_matrix.copy().astype(float)
        details = {
            'method': 'Min-Max Normalization',
            'steps': [],
            'criteria_calculations': {}
        }
        
        for j in range(decision_matrix.shape[1]):
            col = decision_matrix[:, j].astype(float)
            min_val = np.min(col)
            max_val = np.max(col)
            range_val = max_val - min_val
            
            if range_val == 0:
                normalized[:, j] = 1.0
            else:
                if cost_benefit[j].lower() == 'benefit':
                    normalized[:, j] = (col - min_val) / range_val
                else:  # cost
                    normalized[:, j] = (max_val - col) / range_val
            
            details['criteria_calculations'][f'Criterion {j+1}'] = {
                'min': float(min_val),
                'max': float(max_val),
                'range': float(range_val),
                'type': cost_benefit[j],
                'formula': f'{"(x - min)/(max - min)" if cost_benefit[j].lower() == "benefit" else "(max - x)/(max - min)"}'
            }
        
        return normalized, details
    
    
    @staticmethod
    def linear_sum_normalization(decision_matrix: np.ndarray,
                                cost_benefit: List[str]) -> Tuple[np.ndarray, dict]:
        """
        Linear Sum Normalization (also called Vector Normalization with sum)
        Formula: x_ij / sum(x_ij) for benefit, sum(x_ij) / x_ij for cost
        
        Args:
            decision_matrix: MxN matrix
            cost_benefit: List of criterion types
            
        Returns:
            Normalized matrix and calculation details
        """
        normalized = decision_matrix.copy().astype(float)
        details = {
            'method': 'Linear Sum Normalization',
            'steps': [],
            'criteria_calculations': {}
        }
        
        for j in range(decision_matrix.shape[1]):
            col = decision_matrix[:, j].astype(float)
            col_sum = np.sum(col)
            
            if col_sum == 0:
                normalized[:, j] = 0
            else:
                if cost_benefit[j].lower() == 'benefit':
                    normalized[:, j] = col / col_sum
                else:  # cost
                    # For cost: invert first then normalize
                    inverted = 1 / col
                    inverted_sum = np.sum(inverted)
                    normalized[:, j] = inverted / inverted_sum
            
            details['criteria_calculations'][f'Criterion {j+1}'] = {
                'sum': float(col_sum),
                'type': cost_benefit[j],
                'formula': f'{"x_ij / Σx_ij" if cost_benefit[j].lower() == "benefit" else "Σ(1/x_ij) / (1/x_ij)"}'
            }
        
        return normalized, details
    
    
    @staticmethod
    def vector_normalization(decision_matrix: np.ndarray,
                           cost_benefit: List[str]) -> Tuple[np.ndarray, dict]:
        """
        Vector Normalization (Euclidean Normalization)
        Formula: x_ij / sqrt(sum(x_ij^2))
        
        Args:
            decision_matrix: MxN matrix
            cost_benefit: List of criterion types
            
        Returns:
            Normalized matrix and calculation details
        """
        normalized = decision_matrix.copy().astype(float)
        details = {
            'method': 'Vector Normalization',
            'steps': [],
            'criteria_calculations': {}
        }
        
        for j in range(decision_matrix.shape[1]):
            col = decision_matrix[:, j].astype(float)
            
            # For cost criteria, invert first
            if cost_benefit[j].lower() == 'cost':
                col = 1 / col
            
            # Calculate Euclidean norm
            squared_sum = np.sum(col ** 2)
            euclidean_norm = np.sqrt(squared_sum)
            
            if euclidean_norm == 0:
                normalized[:, j] = 0
            else:
                normalized[:, j] = col / euclidean_norm
            
            details['criteria_calculations'][f'Criterion {j+1}'] = {
                'squared_sum': float(squared_sum),
                'euclidean_norm': float(euclidean_norm),
                'type': cost_benefit[j],
                'formula': f'x_ij / sqrt(Σx_ij²)'
            }
        
        return normalized, details
    
    
    @staticmethod
    def apply_normalization(method: str, 
                           decision_matrix: np.ndarray,
                           cost_benefit: List[str],
                            mcda_method: str = None) -> Tuple[np.ndarray, dict]:
        """
        Apply selected normalization method, optionally per MCDA method
        
        Args:
            method: 'min-max', 'linear-sum', 'vector', or 'classic'
            decision_matrix: Input matrix
            cost_benefit: Criterion types
            mcda_method: MCDA method name, e.g. 'saw', 'promethee', etc.
            Required if method=='classic'
            
        Returns:
            Normalized matrix and details
        """
        if method.lower() == 'min-max':
            return NormalizationEngine.min_max_normalization(decision_matrix, cost_benefit)
        elif method.lower() == 'linear-sum':
            return NormalizationEngine.linear_sum_normalization(decision_matrix, cost_benefit)
        elif method.lower() == 'vector':
            return NormalizationEngine.vector_normalization(decision_matrix, cost_benefit)
        elif method.lower() == 'classic':
            if mcda_method.lower() == 'saw':
                return NormalizationEngine.classic_normalization_saw(decision_matrix, cost_benefit)
            else:
                return NormalizationEngine.min_max_normalization(decision_matrix, cost_benefit)
        else:
            raise ValueError(f"Unknown normalization method: {method}")


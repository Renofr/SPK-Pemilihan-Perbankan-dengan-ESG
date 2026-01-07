"""
utils/validation.py - Input Validation Utilities
"""

import numpy as np
from typing import List, Tuple
import logging

logger = logging.getLogger(__name__)


class ValidationEngine:
    """Handles input validation"""
    
    @staticmethod
    def validate_decision_matrix(matrix: np.ndarray,
                                num_alternatives: int,
                                num_criteria: int) -> Tuple[bool, str]:
        """
        Validate decision matrix
        
        Args:
            matrix: Decision matrix to validate
            num_alternatives: Expected number of rows
            num_criteria: Expected number of columns
            
        Returns:
            (is_valid, message)
        """
        try:
            # Check shape
            if matrix.shape[0] != num_alternatives:
                return False, f"Expected {num_alternatives} alternatives, got {matrix.shape[0]}"
            
            if matrix.shape[1] != num_criteria:
                return False, f"Expected {num_criteria} criteria, got {matrix.shape[1]}"
            
            # Check for NaN values
            if np.isnan(matrix).any():
                return False, "Matrix contains NaN values"
            
            # Check for infinite values
            if np.isinf(matrix).any():
                return False, "Matrix contains infinite values"
            
            # Check at least some variety in each column
            for j in range(num_criteria):
                col = matrix[:, j]
                if np.all(col == col[0]):
                    logger.warning(f"Criterion {j} has all same values")
            
            return True, "Matrix validation passed"
        
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    
    @staticmethod
    def validate_weights(weights: List[float],
                        num_criteria: int) -> Tuple[bool, str]:
        """Validate weight vector"""
        try:
            if len(weights) != num_criteria:
                return False, f"Expected {num_criteria} weights, got {len(weights)}"
            
            # Convert to array
            weights_array = np.array(weights)
            
            # Check all positive
            if np.any(weights_array < 0):
                return False, "All weights must be non-negative"
            
            # Check not all zeros
            if np.sum(weights_array) == 0:
                return False, "Sum of weights must be positive"
            
            return True, "Weights validation passed"
        
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    
    @staticmethod
    def validate_criteria_types(types: List[str],
                               num_criteria: int) -> Tuple[bool, str]:
        """Validate criteria types"""
        try:
            if len(types) != num_criteria:
                return False, f"Expected {num_criteria} types, got {len(types)}"
            
            valid_types = {'benefit', 'cost'}
            for t in types:
                if t.lower() not in valid_types:
                    return False, f"Invalid type: {t}. Must be 'benefit' or 'cost'"
            
            return True, "Criteria types validation passed"
        
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    
    @staticmethod
    def validate_all(decision_matrix: np.ndarray,
                    weights: List[float],
                    criteria_types: List[str],
                    num_alternatives: int,
                    num_criteria: int) -> Tuple[bool, List[str]]:
        """
        Validate all inputs together
        
        Returns:
            (all_valid, list_of_error_messages)
        """
        errors = []
        
        # Validate matrix
        valid, msg = ValidationEngine.validate_decision_matrix(
            decision_matrix, num_alternatives, num_criteria
        )
        if not valid:
            errors.append(msg)
        
        # Validate weights
        valid, msg = ValidationEngine.validate_weights(weights, num_criteria)
        if not valid:
            errors.append(msg)
        
        # Validate types
        valid, msg = ValidationEngine.validate_criteria_types(criteria_types, num_criteria)
        if not valid:
            errors.append(msg)
        
        return len(errors) == 0, errors


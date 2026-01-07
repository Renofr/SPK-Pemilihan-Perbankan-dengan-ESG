"""
main_simple.py - DSS Application WITHOUT numpy/pandas dependency
Works with just PyQt6 and basic Python
"""

import sys
import logging
try:
    from PyQt6.QtWidgets import (QApplication, QMainWindow, QTabWidget, QWidget, 
                                 QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                                 QSpinBox, QComboBox, QMessageBox, QFileDialog,
                                 QTableWidget, QTableWidgetItem, QHeaderView,
                                 QLineEdit, QDoubleSpinBox)
    from PyQt6.QtCore import Qt
    PYQT_VER = 6
except Exception:
    from PyQt5.QtWidgets import (QApplication, QMainWindow, QTabWidget, QWidget, 
                                 QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                                 QSpinBox, QComboBox, QMessageBox, QFileDialog,
                                 QTableWidget, QTableWidgetItem, QHeaderView,
                                 QLineEdit, QDoubleSpinBox)
    from PyQt5.QtCore import Qt
    PYQT_VER = 5

try:
    import numpy as np
    from methods.topsis import calculate_topsis
    HAVE_TOPSIS = True
except Exception:
    HAVE_TOPSIS = False
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SimpleDSSApp(QMainWindow):
    """Simplified DSS Application - No numpy required"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Decision Support System - Simple Version (No NumPy)")
        self.setGeometry(100, 100, 1200, 800)
        
        # Data storage
        self.num_criteria = 0
        self.num_alternatives = 0
        self.criteria_names = []
        self.alternative_names = []
        self.criteria_types = []
        self.criteria_weights = []
        self.decision_matrix = []
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        self.tabs = QTabWidget()
        layout = QVBoxLayout(central_widget)
        layout.addWidget(self.tabs)
        
        # Configuration Tab
        self.config_tab = self.create_config_tab()
        self.tabs.addTab(self.config_tab, "1. Configuration")
        
        # Criteria Tab
        self.criteria_tab = self.create_criteria_tab()
        self.tabs.addTab(self.criteria_tab, "2. Criteria")
        
        # Alternatives Tab
        self.alternatives_tab = self.create_alternatives_tab()
        self.tabs.addTab(self.alternatives_tab, "3. Alternatives")
        
        # Results Tab
        self.results_tab = self.create_results_tab()
        self.tabs.addTab(self.results_tab, "4. Results")
        
        self.statusBar().showMessage("Ready")
    
    def create_config_tab(self):
        """Configuration tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Number of criteria
        criteria_layout = QHBoxLayout()
        criteria_layout.addWidget(QLabel("Criteria:"))
        self.criteria_spinbox = QSpinBox()
        self.criteria_spinbox.setMinimum(2)
        self.criteria_spinbox.setMaximum(10)
        self.criteria_spinbox.setValue(3)
        criteria_layout.addWidget(self.criteria_spinbox)
        criteria_layout.addStretch()
        layout.addLayout(criteria_layout)
        
        # Number of alternatives
        alts_layout = QHBoxLayout()
        alts_layout.addWidget(QLabel("Alternatives:"))
        self.alternatives_spinbox = QSpinBox()
        self.alternatives_spinbox.setMinimum(2)
        self.alternatives_spinbox.setMaximum(10)
        self.alternatives_spinbox.setValue(3)
        alts_layout.addWidget(self.alternatives_spinbox)
        alts_layout.addStretch()
        layout.addLayout(alts_layout)
        
        # Configure button
        config_button = QPushButton("Next: Configure Criteria")
        config_button.clicked.connect(self.configure_dss)
        layout.addWidget(config_button)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def configure_dss(self):
        """Configure DSS"""
        try:
            self.num_criteria = self.criteria_spinbox.value()
            self.num_alternatives = self.alternatives_spinbox.value()
            
            self.criteria_names = [f"Criterion {i+1}" for i in range(self.num_criteria)]
            self.alternative_names = [f"Alternative {i+1}" for i in range(self.num_alternatives)]
            self.criteria_types = ['benefit'] * self.num_criteria
            self.criteria_weights = [1.0 / self.num_criteria] * self.num_criteria
            self.decision_matrix = [[0.0 for _ in range(self.num_criteria)] 
                                   for _ in range(self.num_alternatives)]
            
            self.statusBar().showMessage("Configured! Move to Criteria tab.")
            self.tabs.setCurrentIndex(1)
            self.update_criteria_table()
        
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
    
    def create_criteria_tab(self):
        """Criteria tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Configure Criteria:"))
        
        self.criteria_table = QTableWidget()
        self.criteria_table.setColumnCount(4)
        self.criteria_table.setHorizontalHeaderLabels(
            ["Name", "Type", "Weight", ""]
        )
        layout.addWidget(self.criteria_table)
        
        apply_btn = QPushButton("Next: Enter Alternative Data")
        apply_btn.clicked.connect(self.apply_criteria)
        layout.addWidget(apply_btn)
        
        widget.setLayout(layout)
        return widget
    
    def update_criteria_table(self):
        """Update criteria table"""
        if self.num_criteria == 0:
            return
        
        self.criteria_table.setRowCount(self.num_criteria)
        
        for i in range(self.num_criteria):
            # Name
            name_item = QTableWidgetItem(self.criteria_names[i])
            self.criteria_table.setItem(i, 0, name_item)
            
            # Type
            type_combo = QComboBox()
            type_combo.addItems(['benefit', 'cost'])
            type_combo.setCurrentText(self.criteria_types[i])
            self.criteria_table.setCellWidget(i, 1, type_combo)
            
            # Weight
            weight_spin = QDoubleSpinBox()
            weight_spin.setValue(self.criteria_weights[i])
            weight_spin.setMaximum(1.0)
            self.criteria_table.setCellWidget(i, 2, weight_spin)
    
    def apply_criteria(self):
        """Apply criteria configuration"""
        try:
            for i in range(self.num_criteria):
                self.criteria_names[i] = self.criteria_table.item(i, 0).text()
                type_combo = self.criteria_table.cellWidget(i, 1)
                self.criteria_types[i] = type_combo.currentText()
                weight_spin = self.criteria_table.cellWidget(i, 2)
                self.criteria_weights[i] = weight_spin.value()
            
            # Normalize weights
            weight_sum = sum(self.criteria_weights)
            if weight_sum > 0:
                self.criteria_weights = [w / weight_sum for w in self.criteria_weights]
            
            self.statusBar().showMessage("Criteria configured!")
            self.tabs.setCurrentIndex(2)
            self.update_alternatives_table()
        
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
    
    def create_alternatives_tab(self):
        """Alternatives tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Enter Alternative Data:"))
        
        self.alts_table = QTableWidget()
        layout.addWidget(self.alts_table)
        
        calc_btn = QPushButton("Calculate TOPSIS Method")
        calc_btn.clicked.connect(self.calculate_topsis_simple)
        layout.addWidget(calc_btn)
        
        widget.setLayout(layout)
        return widget
    
    def update_alternatives_table(self):
        """Update alternatives table"""
        if self.num_criteria == 0 or self.num_alternatives == 0:
            return
        
        self.alts_table.setColumnCount(self.num_criteria + 1)
        headers = ["Alternative"] + self.criteria_names
        self.alts_table.setHorizontalHeaderLabels(headers)
        self.alts_table.setRowCount(self.num_alternatives)
        
        for i in range(self.num_alternatives):
            # Alternative name
            name_item = QTableWidgetItem(self.alternative_names[i])
            self.alts_table.setItem(i, 0, name_item)
            
            # Data cells
            for j in range(self.num_criteria):
                edit = QLineEdit()
                # show current numeric value as plain string; users can enter formatted numbers
                edit.setText(str(self.decision_matrix[i][j]))
                edit.setPlaceholderText('e.g. 144.506,2 or 1.221.425')
                self.alts_table.setCellWidget(i, j+1, edit)
    
    def collect_alternatives_data(self):
        """Collect data from alternatives table"""
        try:
            for i in range(self.num_alternatives):
                item = self.alts_table.item(i, 0)
                if item:
                    self.alternative_names[i] = item.text()
                for j in range(self.num_criteria):
                    widget = self.alts_table.cellWidget(i, j+1)
                    if widget is None:
                        val = 0.0
                    else:
                        # If using QLineEdit, parse formatted numbers
                        try:
                            text = widget.text()
                        except Exception:
                            # Fallback for non-line widgets
                            try:
                                val = float(widget.value())
                            except Exception:
                                val = 0.0
                        else:
                            val = self.parse_number_string(text)
                    self.decision_matrix[i][j] = val
            return True
        except Exception as e:
            logger.error(f"Error collecting data: {e}")
            return False

    def parse_number_string(self, s: str) -> float:
        """Parse numbers like '144.506,2' or '1.221.425' into float.

        Rules:
        - If both '.' and ',' present: assume '.' is thousands separator and ',' is decimal.
        - If only ',' present: ',' is decimal separator.
        - If only '.' present: '.' is decimal separator.
        - Remove spaces.
        """
        if s is None:
            return 0.0
        s = str(s).strip().replace(' ', '')
        if s == '':
            return 0.0

        # Both present -> thousands '.' and decimal ','
        if '.' in s and ',' in s:
            s = s.replace('.', '').replace(',', '.')
        elif ',' in s and '.' not in s:
            s = s.replace(',', '.')

        # Remove any non numeric (except minus and dot)
        import re
        cleaned = re.sub(r'[^0-9.-]', '', s)
        try:
            return float(cleaned)
        except Exception:
            return 0.0
    
    def calculate_saw_simple(self):
        """Calculate SAW method (Simple Additive Weighting)"""
        try:
            if not self.collect_alternatives_data():
                raise ValueError("Error collecting data")
            
            # Normalize decision matrix (min-max)
            normalized = []
            for i in range(self.num_alternatives):
                normalized_row = []
                for j in range(self.num_criteria):
                    col_values = [self.decision_matrix[k][j] for k in range(self.num_alternatives)]
                    min_val = min(col_values)
                    max_val = max(col_values)
                    
                    if max_val - min_val == 0:
                        norm_val = 1.0
                    else:
                        if self.criteria_types[j].lower() == 'benefit':
                            norm_val = (self.decision_matrix[i][j] - min_val) / (max_val - min_val)
                        else:  # cost
                            norm_val = (max_val - self.decision_matrix[i][j]) / (max_val - min_val)
                    
                    normalized_row.append(norm_val)
                normalized.append(normalized_row)
            
            # Calculate SAW scores
            scores = []
            for i in range(self.num_alternatives):
                score = sum(normalized[i][j] * self.criteria_weights[j] 
                           for j in range(self.num_criteria))
                scores.append((self.alternative_names[i], score, i))
            
            # Sort by score (descending)
            scores.sort(key=lambda x: x[1], reverse=True)
            
            # Display results
            self.show_results(scores)
            
            self.statusBar().showMessage("SAW calculation complete!")
        
        except Exception as e:
            QMessageBox.critical(self, "Calculation Error", str(e))
            logger.error(f"Calculation error: {e}")
    
    def create_results_tab(self):
        """Results tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Results:"))
        
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(3)
        self.results_table.setHorizontalHeaderLabels(["Alternative", "Score", "Rank"])
        layout.addWidget(self.results_table)
        
        export_btn = QPushButton("Export to Excel")
        export_btn.clicked.connect(self.export_to_excel)
        layout.addWidget(export_btn)
        
        widget.setLayout(layout)
        return widget
    
    def show_results(self, scores):
        """Show results in results tab"""
        self.results_table.setRowCount(len(scores))
        
        for rank, (alt_name, score, idx) in enumerate(scores, 1):
            self.results_table.setItem(rank-1, 0, QTableWidgetItem(alt_name))
            self.results_table.setItem(rank-1, 1, QTableWidgetItem(f"{score:.6f}"))
            self.results_table.setItem(rank-1, 2, QTableWidgetItem(str(rank)))
        
        self.tabs.setCurrentIndex(3)
        self.results_data = scores
    
    def export_to_excel(self):
        """Export results to Excel"""
        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Save Results", "", "Excel Files (*.xlsx)"
            )
            if not file_path:
                return
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Results"
            
            # Headers
            ws['A1'] = "Alternative"
            ws['B1'] = "Score"
            ws['C1'] = "Rank"
            
            # Data
            for i, (alt_name, score, _) in enumerate(self.results_data, 2):
                ws[f'A{i}'] = alt_name
                ws[f'B{i}'] = score
                ws[f'C{i}'] = i - 1
            
            wb.save(file_path)
            QMessageBox.information(self, "Success", f"Exported to {file_path}")
        
        except Exception as e:
            QMessageBox.critical(self, "Export Error", str(e))

    def calculate_topsis_simple(self):
        """Calculate TOPSIS method using the existing simple GUI"""
        try:
            if not HAVE_TOPSIS:
                raise ImportError("TOPSIS implementation or numpy not available. Install numpy and ensure methods/topsis.py is present.")

            if not self.collect_alternatives_data():
                raise ValueError("Error collecting data")

            # Build normalized matrix (min-max) same as SAW section
            m = self.num_alternatives
            n = self.num_criteria
            normalized = []
            for i in range(m):
                normalized_row = []
                for j in range(n):
                    col_values = [self.decision_matrix[k][j] for k in range(m)]
                    min_val = min(col_values)
                    max_val = max(col_values)

                    if max_val - min_val == 0:
                        norm_val = 1.0
                    else:
                        if self.criteria_types[j].lower() == 'benefit':
                            norm_val = (self.decision_matrix[i][j] - min_val) / (max_val - min_val)
                        else:  # cost
                            norm_val = (max_val - self.decision_matrix[i][j]) / (max_val - min_val)

                    normalized_row.append(norm_val)
                normalized.append(normalized_row)

            # Convert to numpy arrays for TOPSIS
            norm_np = np.array(normalized, dtype=float)
            weights_np = np.array(self.criteria_weights, dtype=float)

            # Call TOPSIS implementation
            result = calculate_topsis(norm_np, weights_np, self.alternative_names, self.criteria_types)

            # Prepare scores for display: result['scores'] is a list aligned with alternatives
            scores = []
            for i, name in enumerate(self.alternative_names):
                score = result.get('scores', [0]*m)[i]
                scores.append((name, float(score), i))

            # Sort by score descending
            scores.sort(key=lambda x: x[1], reverse=True)

            # Show results
            self.show_results(scores)
            self.statusBar().showMessage("TOPSIS calculation complete!")

        except Exception as e:
            QMessageBox.critical(self, "Calculation Error", str(e))
            logger.error(f"Calculation error: {e}")


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    window = SimpleDSSApp()
    window.show()
    exec_fn = getattr(app, 'exec', getattr(app, 'exec_', None))
    sys.exit(exec_fn())


if __name__ == '__main__':
    main()


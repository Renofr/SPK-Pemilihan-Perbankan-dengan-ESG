"""
desktop_app/main.py
Main PyQt6 Decision Support System Application
"""

import sys
import logging

# Try to import PyQt6, fall back to PyQt5, otherwise continue in console mode
PYQT_VER = None
try:
    from PyQt6.QtWidgets import (QApplication, QMainWindow, QTabWidget, QWidget, 
                                 QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                                 QSpinBox, QComboBox, QMessageBox, QFileDialog,
                                 QTableWidget, QTableWidgetItem, QHeaderView,
                                 QDialog, QFormLayout, QDoubleSpinBox, QListWidget,
                                 QListWidgetItem, QProgressBar, QStatusBar)
    from PyQt6.QtCore import Qt, QThread, pyqtSignal
    from PyQt6.QtGui import QFont, QColor
    PYQT_VER = 6
except Exception:
    try:
        from PyQt5.QtWidgets import (QApplication, QMainWindow, QTabWidget, QWidget, 
                                     QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                                     QSpinBox, QComboBox, QMessageBox, QFileDialog,
                                     QTableWidget, QTableWidgetItem, QHeaderView,
                                     QDialog, QFormLayout, QDoubleSpinBox, QListWidget,
                                     QListWidgetItem, QProgressBar, QStatusBar)
        from PyQt5.QtCore import Qt, QThread, pyqtSignal
        from PyQt5.QtGui import QFont, QColor
        PYQT_VER = 5
    except Exception:
        PYQT_VER = None
# If PyQt isn't available, create lightweight dummy Qt classes/signals so
# module can be imported for console fallback without crashing at class definition time.
if PYQT_VER is None:
    class _DummySignal:
        def __init__(self, *args, **kwargs):
            pass
        def emit(self, *args, **kwargs):
            pass

    def pyqtSignal(*args, **kwargs):
        return _DummySignal()

    # Create dummy Qt widget/layout classes used as base classes in the GUI code
    dummy_names = [
        'QApplication', 'QMainWindow', 'QTabWidget', 'QWidget', 'QVBoxLayout', 'QHBoxLayout',
        'QPushButton', 'QLabel', 'QSpinBox', 'QComboBox', 'QMessageBox', 'QFileDialog',
        'QTableWidget', 'QTableWidgetItem', 'QHeaderView', 'QDialog', 'QFormLayout',
        'QDoubleSpinBox', 'QListWidget', 'QListWidgetItem', 'QProgressBar', 'QStatusBar',
        'QThread', 'QFont', 'QColor'
    ]
    for _name in dummy_names:
        globals()[_name] = type(_name, (object,), {})
    Qt = None
HAVE_NUMPY = False
HAVE_PANDAS = False
try:
    import numpy as np
    HAVE_NUMPY = True
except Exception:
    np = None

try:
    import pandas as pd
    HAVE_PANDAS = True
except Exception:
    pd = None

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
except Exception:
    Workbook = None
    Font = PatternFill = Alignment = None

# Import utility modules (best-effort)
try:
    from utils.normalization import NormalizationEngine
except Exception:
    NormalizationEngine = None

try:
    from utils.weighting import WeightingEngine
except Exception:
    WeightingEngine = None

# Import MCDA methods (best-effort)
try:
    from methods.saw import calculate_saw
except Exception:
    calculate_saw = None

try:
    from methods.topsis import calculate_topsis
except Exception:
    calculate_topsis = None

try:
    from methods.vikor import calculate_vikor
except Exception:
    calculate_vikor = None

try:
    from methods.ahp import calculate_ahp
except Exception:
    calculate_ahp = None

try:
    from methods.promethee import calculate_promethee
except Exception:
    calculate_promethee = None

try:
    from methods.smart import calculate_smart
except Exception:
    calculate_smart = None

try:
    from methods.exponential import calculate_exponential
except Exception:
    calculate_exponential = None

try:
    from methods.profile_matching import calculate_profile_matching
except Exception:
    calculate_profile_matching = None

# Setup logging
logging.basicConfig(level=logging.INFO, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class CalculationWorker(QThread):
    """Worker thread for calculations"""
    finished = pyqtSignal()
    error = pyqtSignal(str)
    progress = pyqtSignal(int)


class DSSMainWindow(QMainWindow):
    """Main DSS Application Window"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Decision Support System - ESG Bank Evaluation (SAW Method)")
        self.setGeometry(100, 100, 1400, 900)
        
        # Data storage
        self.num_criteria = 0
        self.num_alternatives = 0
        self.criteria_names = []
        self.alternative_names = []
        self.criteria_types = []  # benefit or cost
        self.criteria_weights = []
        self.decision_matrix = None
        self.normalization_method = 'min-max'
        self.weighting_method = 'manual'
        self.calculation_log = []
        self.results = {}
        
        # Pre-load ESG bank data
        self.load_esg_bank_data()
        
        # Setup UI
        self.setup_ui()
    
    def load_esg_bank_data(self):
        """Load ESG bank example data (editable dummy data)"""
        # 5 banks, 6 criteria
        self.num_alternatives = 5
        self.num_criteria = 6
        
        # Criteria setup
        self.criteria_names = [
            'Emisi GRK',
            'Konsumsi Energi',
            'Pegawai Perempuan (%)',
            'Penyelesaian Keluhan (%)',
            'Pemasok Lokal (%)',
            'TJSL'
        ]
        self.criteria_types = ['cost', 'cost', 'benefit', 'benefit', 'benefit', 'benefit']
        # Bobot sesuai tabel: C1=0.15, C2=0.15, C3-C6=0.175 (total=1)
        self.criteria_weights = [0.15, 0.15, 0.175, 0.175, 0.175, 0.175]
        
        # Alternative names
        self.alternative_names = ['BCA', 'BNI', 'Mandiri', 'BTN', 'BRI']
        
        # Decision matrix: 5 banks × 6 criteria (DUMMY DATA - User can edit)
        self.decision_matrix = [
            [144506.20, 1221425, 61.1, 97.4, 94.6, 169.8],      # BCA
            [186541.40, 2975418, 52.0, 99.9, 92.1, 129.9],      # BNI
            [537482.00, 2482227, 52.4, 100.0, 99.0, 250.0],     # Mandiri
            [68128.00, 495403, 51.06, 98.45, 100.0, 8.96],      # BTN
            [521042.00, 2467054, 41.19, 99.81, 99.63, 343.08]   # BRI
        ]
        
        # Convert to numpy array if available
        if HAVE_NUMPY:
            self.decision_matrix = np.array(self.decision_matrix, dtype=float)
        
        self.statusBar().showMessage("Dummy data loaded. Edit and click Calculate.")
        
    def setup_ui(self):
        """Setup user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create tab widget
        self.tabs = QTabWidget()
        layout = QVBoxLayout(central_widget)
        layout.addWidget(self.tabs)
        
        # Create tabs
        self.criteria_tab = self.create_criteria_tab()
        self.alternatives_tab = self.create_alternatives_tab()
        self.results_tab = self.create_results_tab()
        self.methods_tabs = {}
        
        self.tabs.addTab(self.criteria_tab, "1. Criteria & Weights")
        self.tabs.addTab(self.alternatives_tab, "2. Input Data")
        self.tabs.addTab(self.results_tab, "3. Results")
        
        # Add method tabs (initially empty)
        self.update_method_tabs()
        
        # Status bar
        self.statusBar().showMessage("Ready - Edit data and click Calculate")
        
    def create_results_tab(self):
        """Create Results tab for SAW and TOPSIS"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Decision Support System - Results")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(12)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Button layout
        btn_layout = QHBoxLayout()
        
        saw_btn = QPushButton("Calculate SAW")
        saw_btn.clicked.connect(self.calculate_saw)
        btn_layout.addWidget(saw_btn)
        
        topsis_btn = QPushButton("Calculate TOPSIS")
        topsis_btn.clicked.connect(self.calculate_topsis_method)
        btn_layout.addWidget(topsis_btn)
        
        export_btn = QPushButton("Export Results")
        export_btn.clicked.connect(self.export_results_excel)
        btn_layout.addWidget(export_btn)
        
        layout.addLayout(btn_layout)
        
        # Results table
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(4)
        self.results_table.setHorizontalHeaderLabels(["Rank", "Alternative", "Score", "Method"])
        layout.addWidget(self.results_table)
        
        widget.setLayout(layout)
        return widget
    
    def calculate_saw(self):
        """Calculate SAW (Simple Additive Weighting) method"""
        try:
            # Collect data from table
            if not self.collect_alternatives_data():
                raise ValueError("Error collecting data from table")
            
            # Ensure data is in list format
            if HAVE_NUMPY and isinstance(self.decision_matrix, np.ndarray):
                decision_matrix = self.decision_matrix.tolist()
            else:
                decision_matrix = self.decision_matrix
            
            m = len(decision_matrix)
            n = len(decision_matrix[0])
            
            # Step 1: Normalize decision matrix (min-max)
            normalized = []
            for i in range(m):
                normalized_row = []
                for j in range(n):
                    col_values = [decision_matrix[k][j] for k in range(m)]
                    min_val = min(col_values)
                    max_val = max(col_values)
                    
                    if max_val - min_val == 0:
                        norm_val = 1.0
                    else:
                        if self.criteria_types[j].lower() == 'benefit':
                            norm_val = (decision_matrix[i][j] - min_val) / (max_val - min_val)
                        else:  # cost
                            norm_val = (max_val - decision_matrix[i][j]) / (max_val - min_val)
                    normalized_row.append(norm_val)
                normalized.append(normalized_row)
            
            # Step 2: Calculate SAW scores
            scores = []
            for i in range(m):
                score = sum(normalized[i][j] * self.criteria_weights[j] for j in range(n))
                scores.append((self.alternative_names[i], score, 'SAW'))
            
            # Sort by score (descending)
            scores.sort(key=lambda x: x[1], reverse=True)
            
            # Display results
            self.display_results(scores)
            self.statusBar().showMessage("SAW calculation complete!")
        
        except Exception as e:
            QMessageBox.critical(self, "SAW Error", str(e))
            logger.error(f"SAW error: {e}")
    
    def calculate_topsis_method(self):
        """Calculate TOPSIS method"""
        try:
            if not HAVE_NUMPY:
                raise ImportError("NumPy is required for TOPSIS. Install with: pip install numpy")
            
            # Collect data
            if not self.collect_alternatives_data():
                raise ValueError("Error collecting data")
            
            # Ensure numpy arrays
            if isinstance(self.decision_matrix, list):
                decision_matrix = np.array(self.decision_matrix, dtype=float)
            else:
                decision_matrix = self.decision_matrix
            
            weights = np.array(self.criteria_weights, dtype=float)
            m, n = decision_matrix.shape
            
            # Step 1: Normalize using vector normalization
            norm_matrix = np.zeros_like(decision_matrix)
            for j in range(n):
                col_sum_sq = np.sum(decision_matrix[:, j] ** 2)
                if col_sum_sq > 0:
                    norm_matrix[:, j] = decision_matrix[:, j] / np.sqrt(col_sum_sq)
                else:
                    norm_matrix[:, j] = decision_matrix[:, j]
            
            # Step 2: Weight normalized matrix
            weighted_matrix = norm_matrix * weights
            
            # Step 3: Determine ideal and negative-ideal solutions
            ideal_solution = np.zeros(n)
            negative_ideal = np.zeros(n)
            
            for j in range(n):
                if self.criteria_types[j].lower() == 'benefit':
                    ideal_solution[j] = np.max(weighted_matrix[:, j])
                    negative_ideal[j] = np.min(weighted_matrix[:, j])
                else:  # cost
                    ideal_solution[j] = np.min(weighted_matrix[:, j])
                    negative_ideal[j] = np.max(weighted_matrix[:, j])
            
            # Step 4: Calculate distances
            distance_positive = np.sqrt(np.sum((weighted_matrix - ideal_solution) ** 2, axis=1))
            distance_negative = np.sqrt(np.sum((weighted_matrix - negative_ideal) ** 2, axis=1))
            
            # Step 5: Calculate relative closeness
            topsis_scores = []
            for i in range(m):
                if (distance_positive[i] + distance_negative[i]) > 0:
                    closeness = distance_negative[i] / (distance_positive[i] + distance_negative[i])
                else:
                    closeness = 0.0
                topsis_scores.append((self.alternative_names[i], closeness, 'TOPSIS'))
            
            # Sort by score (descending)
            topsis_scores.sort(key=lambda x: x[1], reverse=True)
            
            # Display results
            self.display_results(topsis_scores)
            self.statusBar().showMessage("TOPSIS calculation complete!")
        
        except Exception as e:
            QMessageBox.critical(self, "TOPSIS Error", str(e))
            logger.error(f"TOPSIS error: {e}")
    
    def collect_alternatives_data(self):
        """Collect data from alternatives table"""
        try:
            for i in range(self.num_alternatives):
                # Collect alternative name
                item = self.alternatives_table.item(i, 0)
                if item:
                    self.alternative_names[i] = item.text()
                
                # Collect criteria values
                for j in range(self.num_criteria):
                    spin = self.alternatives_table.cellWidget(i, j+1)
                    if spin:
                        value = spin.value()
                        if HAVE_NUMPY and isinstance(self.decision_matrix, np.ndarray):
                            self.decision_matrix[i, j] = value
                        else:
                            self.decision_matrix[i][j] = value
            return True
        except Exception as e:
            logger.error(f"Data collection error: {e}")
            return False
    
    def display_results(self, scores):
        """Display results in table"""
        self.results_table.setRowCount(len(scores))
        
        for rank, (alt_name, score, method) in enumerate(scores, 1):
            self.results_table.setItem(rank-1, 0, QTableWidgetItem(str(rank)))
            self.results_table.setItem(rank-1, 1, QTableWidgetItem(alt_name))
            self.results_table.setItem(rank-1, 2, QTableWidgetItem(f"{score:.6f}"))
            self.results_table.setItem(rank-1, 3, QTableWidgetItem(method))
        
        self.results_table.resizeColumnsToContents()
        self.current_results = scores
    
    def export_results_excel(self):
        """Export results to Excel"""
        try:
            if Workbook is None or not hasattr(self, 'current_results'):
                QMessageBox.warning(self, "Export", "No results to export or openpyxl not installed.")
                return
            
            file_path, _ = QFileDialog.getSaveFileName(self, "Save Results", "", "Excel Files (*.xlsx)")
            if not file_path:
                return
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Results"
            
            # Headers
            ws['A1'] = "Rank"
            ws['B1'] = "Alternative"
            ws['C1'] = "Score"
            ws['D1'] = "Method"
            
            # Data
            for i, (alt_name, score, method) in enumerate(self.current_results, 2):
                ws[f'A{i}'] = i - 1
                ws[f'B{i}'] = alt_name
                ws[f'C{i}'] = score
                ws[f'D{i}'] = method
            
            wb.save(file_path)
            QMessageBox.information(self, "Success", f"Results exported to {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Export Error", str(e))
    
    def create_criteria_tab(self):
        """Criteria and weights tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Instructions
        layout.addWidget(QLabel("Configure Criteria Names, Types (Benefit/Cost), and Weights"))
        
        # Criteria table
        self.criteria_table = QTableWidget()
        self.criteria_table.setColumnCount(4)
        self.criteria_table.setHorizontalHeaderLabels(
            ["Criterion Name", "Type", "Weight (%)", ""]
        )
        layout.addWidget(self.criteria_table)
        
        # Apply weights button
        button_layout = QHBoxLayout()
        self.apply_criteria_button = QPushButton("Apply Criteria & Go to Data Input")
        self.apply_criteria_button.clicked.connect(self.apply_criteria_config)
        button_layout.addWidget(self.apply_criteria_button)
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        widget.setLayout(layout)
        
        # Populate on first load
        self.update_criteria_table()
        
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
            
            # Type combo
            type_combo = QComboBox()
            type_combo.addItems(['benefit', 'cost'])
            type_combo.setCurrentText(self.criteria_types[i])
            self.criteria_table.setCellWidget(i, 1, type_combo)
            
            # Weight spin
            weight_spin = QDoubleSpinBox()
            weight_spin.setMinimum(0.0)
            weight_spin.setMaximum(100.0)
            weight_spin.setValue(self.criteria_weights[i] * 100)
            self.criteria_table.setCellWidget(i, 2, weight_spin)
        
        # Resize columns
        self.criteria_table.resizeColumnsToContents()
    
    def apply_criteria_config(self):
        """Apply criteria configuration"""
        try:
            for i in range(self.num_criteria):
                # Update name
                self.criteria_names[i] = self.criteria_table.item(i, 0).text()
                
                # Update type
                type_combo = self.criteria_table.cellWidget(i, 1)
                self.criteria_types[i] = type_combo.currentText()
                
                # Update weights
                weight_spin = self.criteria_table.cellWidget(i, 2)
                self.criteria_weights[i] = weight_spin.value() / 100
            
            # Normalize weights
            weight_sum = sum(self.criteria_weights)
            if weight_sum > 0:
                self.criteria_weights = [w / weight_sum for w in self.criteria_weights]
            
            self.statusBar().showMessage("Criteria configured. Enter alternative data in next tab.")
            self.tabs.setCurrentIndex(2)
            self.update_alternatives_table()
            
        except Exception as e:
            QMessageBox.critical(self, "Configuration Error", str(e))
            logger.error(f"Error: {e}")
    
    def create_alternatives_tab(self):
        """Alternatives data input tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Instructions
        title = QLabel("Input Data for Alternatives (Editable Dummy Data)")
        title_font = QFont()
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Alternatives table
        self.alternatives_table = QTableWidget()
        layout.addWidget(self.alternatives_table)
        
        # Populate table
        self.update_alternatives_table()
        
        widget.setLayout(layout)
        return widget
    
    def update_alternatives_table(self):
        """Update alternatives data table with dummy data"""
        if self.num_criteria == 0 or self.num_alternatives == 0:
            return
        
        self.alternatives_table.setColumnCount(self.num_criteria + 1)
        
        headers = ["Alternative"] + self.criteria_names
        self.alternatives_table.setHorizontalHeaderLabels(headers)
        
        self.alternatives_table.setRowCount(self.num_alternatives)
        
        for i in range(self.num_alternatives):
            # Alternative name (editable)
            name_item = QTableWidgetItem(self.alternative_names[i])
            self.alternatives_table.setItem(i, 0, name_item)
            
            # Data cells (editable with dummy values)
            for j in range(self.num_criteria):
                spin = QDoubleSpinBox()
                spin.setMinimum(-10000)
                spin.setMaximum(1000000)
                spin.setDecimals(2)
                
                # Load dummy value from decision_matrix
                if HAVE_NUMPY and isinstance(self.decision_matrix, np.ndarray):
                    value = self.decision_matrix[i, j]
                else:
                    value = self.decision_matrix[i][j]
                
                spin.setValue(value)
                self.alternatives_table.setCellWidget(i, j+1, spin)
        
        self.alternatives_table.resizeColumnsToContents()
    
    def collect_data(self):
        """Collect data from tables"""
        try:
            # Collect alternative names
            for i in range(self.num_alternatives):
                self.alternative_names[i] = self.alternatives_table.item(i, 0).text()
            
            # Collect decision matrix
            for i in range(self.num_alternatives):
                for j in range(self.num_criteria):
                    spin = self.alternatives_table.cellWidget(i, j+1)
                    self.decision_matrix[i, j] = spin.value()
            
            return True
        except Exception as e:
            logger.error(f"Data collection error: {e}")
            return False
    
    def calculate_methods(self):
        """Calculate all MCDA methods"""
        try:
            if not self.collect_data():
                raise ValueError("Error collecting data")
            
            self.statusBar().showMessage("Calculating methods...")
            self.results = {}

            # Convert to numpy array if needed
            weights = np.array(self.criteria_weights)
            
            # Normalize matrix for each method (if using classic)
            normalized_saw, norm_saw = NormalizationEngine.apply_normalization(
                self.normalization_method, self.decision_matrix, self.criteria_types, mcda_method="saw"
            )
            
            self.calculation_log.append(f"SAW Normalization: {self.normalization_method}")
            self.calculation_log.append(f"SAW Normalization details: {norm_saw}")
            
            normalized_matrix, norm_details = NormalizationEngine.apply_normalization(
                self.normalization_method, self.decision_matrix, self.criteria_types, mcda_method="other"
            )
            
            self.calculation_log.append(f"Normalization: {self.normalization_method}")
            self.calculation_log.append(f"Normalization details: {norm_details}")
            
            
            
            # Calculate each method
            self.results['SAW'] = calculate_saw(normalized_saw, weights, self.alternative_names)
            self.calculation_log.append("SAW calculated")

            self.results['TOPSIS'] = calculate_topsis(normalized_matrix, weights, 
                                                      self.alternative_names, self.criteria_types)

            self.calculation_log.append("TOPSIS calculated")
            
            self.results['VIKOR'] = calculate_vikor(normalized_matrix, weights, 
                                                    self.alternative_names, self.criteria_types)
            self.calculation_log.append("VIKOR calculated")
            
            self.results['PROMETHEE'] = calculate_promethee(self.decision_matrix, weights, 
                                                            self.alternative_names, self.criteria_types)
            self.calculation_log.append("PROMETHEE calculated")
            
            self.results['SMART'] = calculate_smart(normalized_matrix, weights, 
                                                    self.alternative_names, self.criteria_types)
            self.calculation_log.append("SMART calculated")
            
            self.results['Exponential'] = calculate_exponential(self.decision_matrix, weights, 
                                                                self.alternative_names, self.criteria_types)
            self.calculation_log.append("Exponential calculated")
            
            # Profile Matching (requires ideal profile)
            ideal_profile = np.max(self.decision_matrix, axis=0)
            self.results['Profile Matching'] = calculate_profile_matching(
                self.decision_matrix, weights, self.alternative_names, ideal_profile
            )
            self.calculation_log.append("Profile Matching calculated")
            
            self.statusBar().showMessage("All methods calculated successfully!")
            self.update_method_tabs()
            
            QMessageBox.information(self, "Success", "All MCDA methods calculated successfully!")
            
        except Exception as e:
            QMessageBox.critical(self, "Calculation Error", str(e))
            logger.error(f"Calculation error: {e}")
            self.statusBar().showMessage("Calculation failed")
    
    def update_method_tabs(self):
        """Update method tabs with results"""
        # Clear existing method tabs
        while self.tabs.count() > 3:
            self.tabs.removeTab(3)
        
        # Add method result tabs
        for method_name in ['SAW', 'TOPSIS', 'VIKOR', 'PROMETHEE', 'SMART', 
                           'Exponential', 'Profile Matching']:
            tab = self.create_method_tab(method_name)
            self.tabs.addTab(tab, method_name)
    
    def create_method_tab(self, method_name):
        """Create tab for MCDA method results"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        if method_name not in self.results:
            layout.addWidget(QLabel("Method not yet calculated"))
            widget.setLayout(layout)
            return widget
        
        result = self.results[method_name]
        
        # Results summary
        summary_text = f"""
Method: {result.get('method', method_name)}
Best Alternative: {result.get('best_alternative', 'N/A')}
Best Score: {result.get('best_score', 0):.6f}
Worst Alternative: {result.get('worst_alternative', 'N/A')}
Worst Score: {result.get('worst_score', 0):.6f}
        """
        
        layout.addWidget(QLabel(summary_text))
        
        # Results table
        results_table = QTableWidget()
        results_table.setColumnCount(3)
        results_table.setHorizontalHeaderLabels(["Alternative", "Score", "Ranking"])
        results_table.setRowCount(len(self.alternative_names))
        
        scores = result.get('scores', [0] * len(self.alternative_names))
        rankings = result.get('rankings', list(range(1, len(self.alternative_names) + 1)))
        
        for i, alt_name in enumerate(self.alternative_names):
            results_table.setItem(i, 0, QTableWidgetItem(alt_name))
            results_table.setItem(i, 1, QTableWidgetItem(f"{scores[i]:.6f}"))
            results_table.setItem(i, 2, QTableWidgetItem(str(rankings[i])))
        
        results_table.resizeColumnsToContents()
        layout.addWidget(results_table)
        
        # Detailed calculations
        calc_text = "Detailed Calculation Steps:\n\n"
        if 'calculation_steps' in result:
            steps = result['calculation_steps']
            if 'step_by_step' in steps:
                calc_text += "\n".join(steps['step_by_step'])
            elif 'detailed_calculations' in steps:
                for calc in steps['detailed_calculations']:
                    calc_text += str(calc) + "\n"
        
        calc_display = QLabel(calc_text)
        calc_display.setWordWrap(True)
        layout.addWidget(QLabel("Calculations:"))
        layout.addWidget(calc_display)
        
        widget.setLayout(layout)
        return widget
    
    def export_results(self):
        """Export results to Excel"""
        try:
            if not self.results:
                QMessageBox.warning(self, "Export", "No results to export. Calculate methods first.")
                return
            
            file_path, _ = QFileDialog.getSaveFileName(self, "Save Results", "", "Excel Files (*.xlsx)")
            if not file_path:
                return
            
            wb = Workbook()
            wb.remove(wb.active)
            
            # Summary sheet
            summary_sheet = wb.create_sheet("Summary", 0)
            summary_sheet.append(["DSS Results Summary"])
            summary_sheet.append([])
            summary_sheet.append(["Normalization Method", self.normalization_method])
            summary_sheet.append(["Weighting Method", self.weighting_method])
            summary_sheet.append([])
            summary_sheet.append(["Method", "Best Alternative", "Best Score"])
            
            for method_name, result in self.results.items():
                summary_sheet.append([
                    method_name,
                    result.get('best_alternative', 'N/A'),
                    result.get('best_score', 0)
                ])
            
            # Each method sheet
            for method_name, result in self.results.items():
                sheet = wb.create_sheet(method_name)
                
                # Method info
                sheet.append([f"Method: {result.get('method', method_name)}"])
                sheet.append([])
                
                # Results table
                sheet.append(["Alternative", "Score", "Ranking"])
                scores = result.get('scores', [])
                rankings = result.get('rankings', [])
                
                for i, alt_name in enumerate(self.alternative_names):
                    sheet.append([alt_name, scores[i] if i < len(scores) else 0, 
                                 rankings[i] if i < len(rankings) else i+1])
                
                # Auto-fit columns
                for col in sheet.columns:
                    max_length = 0
                    column = col[0].column_letter
                    for cell in col:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    sheet.column_dimensions[column].width = adjusted_width
            
            wb.save(file_path)
            QMessageBox.information(self, "Export", f"Results exported to {file_path}")
            self.statusBar().showMessage(f"Results exported to {file_path}")
            
        except Exception as e:
            QMessageBox.critical(self, "Export Error", str(e))
            logger.error(f"Export error: {e}")


def main():
    """Main application entry point"""
    # If PyQt wasn't imported, provide a console fallback instead of crashing
    if PYQT_VER is None:
        logger.warning("PyQt6 and PyQt5 not available; running console fallback.")
        print("PyQt is not installed. To run the GUI install PyQt6 or PyQt5 (e.g., `pip install PyQt6`).")
        # Minimal non-GUI check: ensure core dependencies are importable
        try:
            import numpy as _np  # noqa: F401
            print("NumPy available.")
        except Exception:
            print("NumPy not available. Some functionality may be limited.")
        return 0

    app = QApplication(sys.argv)
    window = DSSMainWindow()
    window.show()
    exec_fn = getattr(app, 'exec', getattr(app, 'exec_', None))
    sys.exit(exec_fn())


if __name__ == '__main__':
    main()


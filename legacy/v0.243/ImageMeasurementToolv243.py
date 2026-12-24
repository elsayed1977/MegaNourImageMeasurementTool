import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw
import math
import pandas as pd
import os
import cv2
import numpy as np
from scipy import ndimage
from tkinter import simpledialog

class DetectionParametersDialog(tk.Toplevel):
    """Dialog for fine-tuning OpenCV detection parameters"""
    
    def __init__(self, parent, detector, current_method):
        super().__init__(parent)
        self.detector = detector
        self.current_method = current_method
        self.result = None
        
        self.title("Detection Parameters Tuning")
        self.geometry("500x600")
        self.transient(parent)
        self.grab_set()
        
        # Center the dialog
        self.center_on_parent(parent)
        
        self.setup_ui()
        self.load_current_parameters()
        
    def center_on_parent(self, parent):
        """Center the dialog on the parent window"""
        parent.update_idletasks()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        
        dialog_width = 500
        dialog_height = 600
        
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        self.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")
    
    def setup_ui(self):
        """Setup the parameter tuning interface"""
        main_frame = ttk.Frame(self, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = tk.Label(main_frame, text="OpenCV Detection Parameters", 
                              font=('Segoe UI', 14, 'bold'))
        title_label.pack(pady=(0, 15))
        
        # Method selector
        self.setup_method_selector(main_frame)
        
        # Parameter notebooks for different methods
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Create tabs for each detection method
        self.edge_frame = self.setup_edge_detection_tab()
        self.threshold_frame = self.setup_threshold_detection_tab()
        self.watershed_frame = self.setup_watershed_detection_tab()
        
        self.notebook.add(self.edge_frame, text="Edge Detection")
        self.notebook.add(self.threshold_frame, text="Threshold")
        self.notebook.add(self.watershed_frame, text="Watershed")
        
        # Buttons
        self.setup_buttons(main_frame)
        
        # Bind notebook change event
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)
    
    def setup_method_selector(self, parent):
        """Setup detection method selector"""
        method_frame = ttk.LabelFrame(parent, text="Detection Method", padding=10)
        method_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.method_var = tk.StringVar(value=self.current_method)
        
        methods = [
            ("Edge Detection", "edge"),
            ("Threshold", "threshold"),
            ("Watershed", "watershed")
        ]
        
        for text, value in methods:
            ttk.Radiobutton(method_frame, text=text, value=value,
                           variable=self.method_var,
                           command=self.on_method_change).pack(anchor=tk.W, pady=2)
    
    def setup_edge_detection_tab(self):
        """Setup edge detection parameters"""
        frame = ttk.Frame(self.notebook, padding=10)
        
        # Canny edge detection parameters
        canny_frame = ttk.LabelFrame(frame, text="Canny Edge Detection", padding=10)
        canny_frame.pack(fill=tk.X, pady=5)
        
        # Lower threshold
        ttk.Label(canny_frame, text="Lower Threshold:").pack(anchor=tk.W)
        self.edge_lower_var = tk.IntVar(value=30)
        lower_scale = ttk.Scale(canny_frame, from_=1, to=100, 
                               variable=self.edge_lower_var, orient=tk.HORIZONTAL)
        lower_scale.pack(fill=tk.X, pady=2)
        self.edge_lower_label = ttk.Label(canny_frame, text="30")
        self.edge_lower_label.pack(anchor=tk.E)
        lower_scale.configure(command=lambda v: self.edge_lower_label.config(text=str(int(float(v)))))
        
        # Upper threshold
        ttk.Label(canny_frame, text="Upper Threshold:").pack(anchor=tk.W, pady=(10,0))
        self.edge_upper_var = tk.IntVar(value=150)
        upper_scale = ttk.Scale(canny_frame, from_=50, to=200, 
                               variable=self.edge_upper_var, orient=tk.HORIZONTAL)
        upper_scale.pack(fill=tk.X, pady=2)
        self.edge_upper_label = ttk.Label(canny_frame, text="150")
        self.edge_upper_label.pack(anchor=tk.E)
        upper_scale.configure(command=lambda v: self.edge_upper_label.config(text=str(int(float(v)))))
        
        # Gaussian blur
        ttk.Label(canny_frame, text="Gaussian Blur Kernel:").pack(anchor=tk.W, pady=(10,0))
        self.edge_blur_var = tk.IntVar(value=5)
        blur_frame = ttk.Frame(canny_frame)
        blur_frame.pack(fill=tk.X, pady=2)
        
        for size in [3, 5, 7, 9]:
            ttk.Radiobutton(blur_frame, text=str(size), value=size,
                           variable=self.edge_blur_var).pack(side=tk.LEFT, padx=5)
        
        # Morphological operations
        morph_frame = ttk.LabelFrame(frame, text="Morphological Operations", padding=10)
        morph_frame.pack(fill=tk.X, pady=5)
        
        # Kernel size
        ttk.Label(morph_frame, text="Kernel Size:").pack(anchor=tk.W)
        self.edge_kernel_var = tk.IntVar(value=3)
        kernel_frame = ttk.Frame(morph_frame)
        kernel_frame.pack(fill=tk.X, pady=2)
        
        for size in [1, 3, 5, 7]:
            ttk.Radiobutton(kernel_frame, text=str(size), value=size,
                           variable=self.edge_kernel_var).pack(side=tk.LEFT, padx=5)
        
        # Minimum area filter
        ttk.Label(morph_frame, text="Minimum Area:").pack(anchor=tk.W, pady=(10,0))
        self.edge_min_area_var = tk.IntVar(value=100)
        area_scale = ttk.Scale(morph_frame, from_=10, to=500, 
                              variable=self.edge_min_area_var, orient=tk.HORIZONTAL)
        area_scale.pack(fill=tk.X, pady=2)
        self.edge_min_area_label = ttk.Label(morph_frame, text="100 px²")
        self.edge_min_area_label.pack(anchor=tk.E)
        area_scale.configure(command=lambda v: self.edge_min_area_label.config(text=f"{int(float(v))} px²"))
        
        return frame
    
    def setup_threshold_detection_tab(self):
        """Setup threshold detection parameters"""
        frame = ttk.Frame(self.notebook, padding=10)
        
        # Adaptive threshold parameters
        thresh_frame = ttk.LabelFrame(frame, text="Adaptive Threshold", padding=10)
        thresh_frame.pack(fill=tk.X, pady=5)
        
        # Block size (must be odd)
        ttk.Label(thresh_frame, text="Block Size:").pack(anchor=tk.W)
        self.thresh_block_var = tk.IntVar(value=11)
        block_frame = ttk.Frame(thresh_frame)
        block_frame.pack(fill=tk.X, pady=2)
        
        for size in [5, 7, 11, 15, 21]:
            ttk.Radiobutton(block_frame, text=str(size), value=size,
                           variable=self.thresh_block_var).pack(side=tk.LEFT, padx=2)
        
        # Constant subtract
        ttk.Label(thresh_frame, text="Constant Subtract:").pack(anchor=tk.W, pady=(10,0))
        self.thresh_constant_var = tk.IntVar(value=2)
        constant_scale = ttk.Scale(thresh_frame, from_=1, to=10, 
                                  variable=self.thresh_constant_var, orient=tk.HORIZONTAL)
        constant_scale.pack(fill=tk.X, pady=2)
        self.thresh_constant_label = ttk.Label(thresh_frame, text="2")
        self.thresh_constant_label.pack(anchor=tk.E)
        constant_scale.configure(command=lambda v: self.thresh_constant_label.config(text=str(int(float(v)))))
        
        # Morphological operations
        morph_frame = ttk.LabelFrame(frame, text="Morphological Cleaning", padding=10)
        morph_frame.pack(fill=tk.X, pady=5)
        
        # Opening iterations
        ttk.Label(morph_frame, text="Opening Iterations:").pack(anchor=tk.W)
        self.thresh_open_iter_var = tk.IntVar(value=1)
        open_scale = ttk.Scale(morph_frame, from_=0, to=5, 
                              variable=self.thresh_open_iter_var, orient=tk.HORIZONTAL)
        open_scale.pack(fill=tk.X, pady=2)
        self.thresh_open_iter_label = ttk.Label(morph_frame, text="1")
        self.thresh_open_iter_label.pack(anchor=tk.E)
        open_scale.configure(command=lambda v: self.thresh_open_iter_label.config(text=str(int(float(v)))))
        
        # Closing iterations
        ttk.Label(morph_frame, text="Closing Iterations:").pack(anchor=tk.W, pady=(10,0))
        self.thresh_close_iter_var = tk.IntVar(value=1)
        close_scale = ttk.Scale(morph_frame, from_=0, to=5, 
                               variable=self.thresh_close_iter_var, orient=tk.HORIZONTAL)
        close_scale.pack(fill=tk.X, pady=2)
        self.thresh_close_iter_label = ttk.Label(morph_frame, text="1")
        self.thresh_close_iter_label.pack(anchor=tk.E)
        close_scale.configure(command=lambda v: self.thresh_close_iter_label.config(text=str(int(float(v)))))
        
        # Minimum area
        ttk.Label(morph_frame, text="Minimum Area:").pack(anchor=tk.W, pady=(10,0))
        self.thresh_min_area_var = tk.IntVar(value=100)
        area_scale = ttk.Scale(morph_frame, from_=10, to=500, 
                              variable=self.thresh_min_area_var, orient=tk.HORIZONTAL)
        area_scale.pack(fill=tk.X, pady=2)
        self.thresh_min_area_label = ttk.Label(morph_frame, text="100 px²")
        self.thresh_min_area_label.pack(anchor=tk.E)
        area_scale.configure(command=lambda v: self.thresh_min_area_label.config(text=f"{int(float(v))} px²"))
        
        return frame
    
    def setup_watershed_detection_tab(self):
        """Setup watershed detection parameters"""
        frame = ttk.Frame(self.notebook, padding=10)
        
        # Distance transform parameters
        dist_frame = ttk.LabelFrame(frame, text="Distance Transform", padding=10)
        dist_frame.pack(fill=tk.X, pady=5)
        
        # Distance threshold
        ttk.Label(dist_frame, text="Distance Threshold:").pack(anchor=tk.W)
        self.watershed_dist_thresh_var = tk.DoubleVar(value=0.7)
        dist_scale = ttk.Scale(dist_frame, from_=0.1, to=0.9, 
                              variable=self.watershed_dist_thresh_var, orient=tk.HORIZONTAL)
        dist_scale.pack(fill=tk.X, pady=2)
        self.watershed_dist_thresh_label = ttk.Label(dist_frame, text="0.7")
        self.watershed_dist_thresh_label.pack(anchor=tk.E)
        dist_scale.configure(command=lambda v: self.watershed_dist_thresh_label.config(text=f"{float(v):.2f}"))
        
        # Morphological parameters
        morph_frame = ttk.LabelFrame(frame, text="Morphological Operations", padding=10)
        morph_frame.pack(fill=tk.X, pady=5)
        
        # Opening iterations
        ttk.Label(morph_frame, text="Opening Iterations:").pack(anchor=tk.W)
        self.watershed_open_iter_var = tk.IntVar(value=2)
        open_scale = ttk.Scale(morph_frame, from_=1, to=5, 
                              variable=self.watershed_open_iter_var, orient=tk.HORIZONTAL)
        open_scale.pack(fill=tk.X, pady=2)
        self.watershed_open_iter_label = ttk.Label(morph_frame, text="2")
        self.watershed_open_iter_label.pack(anchor=tk.E)
        open_scale.configure(command=lambda v: self.watershed_open_iter_label.config(text=str(int(float(v)))))
        
        # Dilation iterations
        ttk.Label(morph_frame, text="Dilation Iterations:").pack(anchor=tk.W, pady=(10,0))
        self.watershed_dilate_iter_var = tk.IntVar(value=3)
        dilate_scale = ttk.Scale(morph_frame, from_=1, to=5, 
                                variable=self.watershed_dilate_iter_var, orient=tk.HORIZONTAL)
        dilate_scale.pack(fill=tk.X, pady=2)
        self.watershed_dilate_iter_label = ttk.Label(morph_frame, text="3")
        self.watershed_dilate_iter_label.pack(anchor=tk.E)
        dilate_scale.configure(command=lambda v: self.watershed_dilate_iter_label.config(text=str(int(float(v)))))
        
        # Advanced settings
        advanced_frame = ttk.LabelFrame(frame, text="Advanced Settings", padding=10)
        advanced_frame.pack(fill=tk.X, pady=5)
        
        # Minimum marker size
        ttk.Label(advanced_frame, text="Minimum Marker Size:").pack(anchor=tk.W)
        self.watershed_min_marker_var = tk.IntVar(value=50)
        marker_scale = ttk.Scale(advanced_frame, from_=10, to=200, 
                                variable=self.watershed_min_marker_var, orient=tk.HORIZONTAL)
        marker_scale.pack(fill=tk.X, pady=2)
        self.watershed_min_marker_label = ttk.Label(advanced_frame, text="50 px²")
        self.watershed_min_marker_label.pack(anchor=tk.E)
        marker_scale.configure(command=lambda v: self.watershed_min_marker_label.config(text=f"{int(float(v))} px²"))
        
        return frame
    
    def setup_buttons(self, parent):
        """Setup dialog buttons"""
        button_frame = ttk.Frame(parent)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="Apply to Current", 
                  command=self.apply_to_current).pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(button_frame, text="Save as Preset", 
                  command=self.save_preset).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Reset to Defaults", 
                  command=self.reset_defaults).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Close", 
                  command=self.destroy).pack(side=tk.RIGHT)
    
    def load_current_parameters(self):
        """Load current parameters from detector"""
        # This would load from the detector's current parameter state
        # For now, we'll use the defaults set in the UI
        
        # Select the appropriate tab based on current method
        method_to_tab = {
            'edge': 0,
            'threshold': 1,
            'watershed': 2
        }
        self.notebook.select(method_to_tab.get(self.current_method, 0))
    
    def on_method_change(self):
        """When detection method changes"""
        new_method = self.method_var.get()
        method_to_tab = {
            'edge': 0,
            'threshold': 1,
            'watershed': 2
        }
        self.notebook.select(method_to_tab.get(new_method, 0))
    
    def on_tab_changed(self, event):
        """When notebook tab changes, update the method"""
        tab_index = self.notebook.index(self.notebook.select())
        index_to_method = {
            0: 'edge',
            1: 'threshold', 
            2: 'watershed'
        }
        self.method_var.set(index_to_method.get(tab_index, 'edge'))
    
    def apply_to_current(self):
        """Apply parameters to current detection method"""
        parameters = self.get_current_parameters()
        self.detector.update_parameters(self.method_var.get(), parameters)
        self.result = parameters
        messagebox.showinfo("Success", "Parameters applied to current detection method!")
    
    def save_preset(self):
        """Save current parameters as a preset"""
        parameters = self.get_current_parameters()
        preset_name = simpledialog.askstring("Save Preset", "Enter preset name:")
        if preset_name:
            # Here you would save to a configuration file or database
            messagebox.showinfo("Success", f"Preset '{preset_name}' saved!")
    
    def reset_defaults(self):
        """Reset parameters to defaults"""
        if messagebox.askyesno("Confirm Reset", "Reset all parameters to default values?"):
            self.load_default_parameters()
    
    def get_current_parameters(self):
        """Get current parameters from UI"""
        method = self.method_var.get()
        
        if method == 'edge':
            return {
                'lower_threshold': self.edge_lower_var.get(),
                'upper_threshold': self.edge_upper_var.get(),
                'blur_kernel': self.edge_blur_var.get(),
                'morph_kernel': self.edge_kernel_var.get(),
                'min_area': self.edge_min_area_var.get()
            }
        elif method == 'threshold':
            return {
                'block_size': self.thresh_block_var.get(),
                'constant': self.thresh_constant_var.get(),
                'open_iterations': self.thresh_open_iter_var.get(),
                'close_iterations': self.thresh_close_iter_var.get(),
                'min_area': self.thresh_min_area_var.get()
            }
        elif method == 'watershed':
            return {
                'distance_threshold': self.watershed_dist_thresh_var.get(),
                'open_iterations': self.watershed_open_iter_var.get(),
                'dilate_iterations': self.watershed_dilate_iter_var.get(),
                'min_marker_size': self.watershed_min_marker_var.get()
            }
    
    def load_default_parameters(self):
        """Load default parameters"""
        # Edge detection defaults
        self.edge_lower_var.set(30)
        self.edge_upper_var.set(150)
        self.edge_blur_var.set(5)
        self.edge_kernel_var.set(3)
        self.edge_min_area_var.set(100)
        
        # Threshold defaults
        self.thresh_block_var.set(11)
        self.thresh_constant_var.set(2)
        self.thresh_open_iter_var.set(1)
        self.thresh_close_iter_var.set(1)
        self.thresh_min_area_var.set(100)
        
        # Watershed defaults
        self.watershed_dist_thresh_var.set(0.7)
        self.watershed_open_iter_var.set(2)
        self.watershed_dilate_iter_var.set(3)
        self.watershed_min_marker_var.set(50)

class ParticleDetector:
    """OpenCV-based particle detection with parameter tuning support"""
    
    def __init__(self):
        self.detection_methods = ['edge', 'threshold', 'watershed']
        self.current_method = 'edge'
        
        # Default parameters
        self.parameters = {
            'edge': {
                'lower_threshold': 30,
                'upper_threshold': 150,
                'blur_kernel': 5,
                'morph_kernel': 3,
                'min_area': 100
            },
            'threshold': {
                'block_size': 11,
                'constant': 2,
                'open_iterations': 1,
                'close_iterations': 1,
                'min_area': 100
            },
            'watershed': {
                'distance_threshold': 0.7,
                'open_iterations': 2,
                'dilate_iterations': 3,
                'min_marker_size': 50
            }
        }
    
    def update_parameters(self, method, new_parameters):
        """Update parameters for a specific method"""
        if method in self.parameters:  # FIXED: Removed invalid syntax
            self.parameters[method].update(new_parameters)
    
    def edge_detection(self, roi_image):
        """Enhanced edge detection with parameter support"""
        try:
            params = self.parameters['edge']
            gray = cv2.cvtColor(roi_image, cv2.COLOR_BGR2GRAY)
            
            # Apply noise reduction with parameterized kernel size
            blur_kernel = params['blur_kernel']
            if blur_kernel % 2 == 0:  # Ensure odd kernel size
                blur_kernel += 1
            blurred = cv2.GaussianBlur(gray, (blur_kernel, blur_kernel), 0)
            
            # Canny edge detection with parameterized thresholds
            edges = cv2.Canny(blurred, params['lower_threshold'], params['upper_threshold'])
            
            # Morphological operations with parameterized kernel
            morph_kernel = np.ones((params['morph_kernel'], params['morph_kernel']), np.uint8)
            edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, morph_kernel)
            edges = cv2.morphologyEx(edges, cv2.MORPH_OPEN, morph_kernel)
            
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                # Filter contours by parameterized minimum area
                valid_contours = []
                for contour in contours:
                    area = cv2.contourArea(contour)
                    if area < params['min_area']:
                        continue
                        
                    hull = cv2.convexHull(contour)
                    hull_area = cv2.contourArea(hull)
                    solidity = float(area) / hull_area if hull_area > 0 else 0
                    
                    if solidity > 0.3:
                        valid_contours.append(contour)
                
                if valid_contours:
                    return max(valid_contours, key=cv2.contourArea)
            
            return None
            
        except Exception as e:
            print(f"Edge detection error: {e}")
            return None
    
    def threshold_detection(self, roi_image):
        """Threshold-based detection with parameter support"""
        try:
            params = self.parameters['threshold']
            gray = cv2.cvtColor(roi_image, cv2.COLOR_BGR2GRAY)
            
            # Adaptive thresholding with parameters
            block_size = params['block_size']
            if block_size % 2 == 0:  # Ensure odd block size
                block_size += 1
                
            thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                         cv2.THRESH_BINARY_INV, block_size, params['constant'])
            
            # Morphological cleanup with parameterized iterations
            kernel = np.ones((3, 3), np.uint8)
            thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, 
                                    iterations=params['open_iterations'])
            thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, 
                                    iterations=params['close_iterations'])
            
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                # Filter by parameterized minimum area
                valid_contours = [c for c in contours if cv2.contourArea(c) > params['min_area']]
                if valid_contours:
                    return max(valid_contours, key=cv2.contourArea)
            
            return None
            
        except Exception as e:
            print(f"Threshold detection error: {e}")
            return None
    
    def watershed_detection(self, roi_image):
        """Watershed algorithm with parameter support"""
        try:
            params = self.parameters['watershed']
            gray = cv2.cvtColor(roi_image, cv2.COLOR_BGR2GRAY)
            
            # Thresholding
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
            
            # Noise removal with parameterized iterations
            kernel = np.ones((3, 3), np.uint8)
            opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, 
                                     iterations=params['open_iterations'])
            
            # Sure background area
            sure_bg = cv2.dilate(opening, kernel, iterations=params['dilate_iterations'])
            
            # Finding sure foreground area
            dist_transform = cv2.distanceTransform(opening, cv2.DIST_L2, 5)
            _, sure_fg = cv2.threshold(dist_transform, 
                                     params['distance_threshold'] * dist_transform.max(), 
                                     255, 0)
            
            # Finding unknown region
            sure_fg = np.uint8(sure_fg)
            unknown = cv2.subtract(sure_bg, sure_fg)
            
            # Marker labelling
            _, markers = cv2.connectedComponents(sure_fg)
            markers = markers + 1
            markers[unknown == 255] = 0
            
            # Apply watershed
            markers = cv2.watershed(roi_image, markers)
            roi_image[markers == -1] = [255, 0, 0]
            
            # Extract contours from markers
            contours = []
            for marker_val in range(2, np.max(markers) + 1):
                mask = np.uint8(markers == marker_val)
                contour, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                if contour and cv2.contourArea(contour[0]) > params['min_marker_size']:
                    contours.extend(contour)
            
            if contours:
                return max(contours, key=cv2.contourArea)
            
            return None
            
        except Exception as e:
            print(f"Watershed detection error: {e}")
            return self.edge_detection(roi_image)  # Fallback to edge detection

class MeasurementManager:
    """Manages measurement data and operations"""
    def __init__(self):
        self.measurements = []
        self.measurement_id = 1
        self.pending_length_measurement = None
        self.pending_width_measurement = None
        self.scale_factor = 1.0
        self.unit = "pixels"
        
    def add_measurement(self, measurement_data, measurement_type):
        """Add a measurement to the data store"""
        if measurement_type == "length":
            # Create new row for length
            length_units = measurement_data['length_pixels'] / self.scale_factor if self.scale_factor > 0 else measurement_data['length_pixels']
            
            measurement = {
                'id': self.measurement_id,
                'l_start_x': measurement_data['start_x'],
                'l_start_y': measurement_data['start_y'],
                'l_end_x': measurement_data['end_x'],
                'l_end_y': measurement_data['end_y'],
                'length_px': measurement_data['length_pixels'],
                'length_units': length_units,
                'w_start_x': None,
                'w_start_y': None,
                'w_end_x': None,
                'w_end_y': None,
                'width_px': None,
                'width_units': None,
                'area': None,
                'canvas_line_id': measurement_data.get('canvas_line_id'),
                'canvas_label_id': measurement_data.get('canvas_label_id'),
            }
            self.measurements.append(measurement)
            self.measurement_id += 1
            return measurement
            
        elif measurement_type == "width":
            # Find the latest measurement without width data
            for measurement in reversed(self.measurements):
                if measurement['width_px'] is None:
                    width_units = measurement_data['length_pixels'] / self.scale_factor if self.scale_factor > 0 else measurement_data['length_pixels']
                    
                    measurement.update({
                        'w_start_x': measurement_data['start_x'],
                        'w_start_y': measurement_data['start_y'],
                        'w_end_x': measurement_data['end_x'],
                        'w_end_y': measurement_data['end_y'],
                        'width_px': measurement_data['length_pixels'],
                        'width_units': width_units,
                        'canvas_line_id_width': measurement_data.get('canvas_line_id'),
                        'canvas_label_id_width': measurement_data.get('canvas_label_id'),
                    })
                    return measurement
            return None
    
    def get_latest_incomplete_measurement(self):
        """Find the latest measurement that has length but no width data"""
        for measurement in reversed(self.measurements):
            if measurement['length_px'] is not None and measurement['width_px'] is None:
                return measurement
        return None
    
    def get_statistics(self):
        """Calculate measurement statistics"""
        length_values = [m['length_units'] for m in self.measurements if m['length_units'] is not None]
        width_values = [m['width_units'] for m in self.measurements if m['width_units'] is not None]
        
        l_count = len(length_values)
        w_count = len(width_values)
        
        stats = {
            'l_count': l_count,
            'w_count': w_count,
            'l_min': min(length_values) if length_values else 0,
            'l_max': max(length_values) if length_values else 0,
            'l_avg': sum(length_values)/len(length_values) if length_values else 0,
            'w_min': min(width_values) if width_values else 0,
            'w_max': max(width_values) if width_values else 0,
            'w_avg': sum(width_values)/len(width_values) if width_values else 0
        }
        
        return stats
    
    def clear_measurements(self):
        # Delete all measurement lines and labels
        for item in self.measurement_items:
            self.canvas.delete(item)
        self.measurement_items = []
        # Delete all contours (including pen-drawn shapes if stored here)
        self.clear_contours()

class CanvasManager:
    """Manages canvas operations with persistent measurement lines and OpenCV contours"""
    def __init__(self, canvas):
        self.canvas = canvas
        self.image = None
        self.original_image = None
        self.photo = None
        self.canvas_image = None
        self.zoom_level = 1.0
        self.current_line = None
        self.start_x = None
        self.start_y = None
        self.original_filename = None
        self.measurement_items = []  # Store measurement canvas items
        self.contour_items = []      # NEW: Store OpenCV contour items
        
    def load_image(self, filename):
        """Load and display an image"""
        try:
            self.image = Image.open(filename)
            self.original_image = self.image.copy()
            self.photo = ImageTk.PhotoImage(self.image)
            self.original_filename = filename
            self.display_image()
            return True
        except Exception as e:
            raise Exception(f"Could not load image: {str(e)}")
    
    def display_image(self):
        """Display the current image while preserving measurement lines"""
        if self.image and self.photo:
            # Clear only the image, keep measurements
            if self.canvas_image:
                self.canvas.delete(self.canvas_image)
            
            # Create new image
            self.canvas_image = self.canvas.create_image(0, 0, anchor=tk.NW, image=self.photo)
            self.canvas.config(scrollregion=self.canvas.bbox(tk.ALL))
            
            # Bring measurements to front
            for item in self.measurement_items:
                self.canvas.tag_raise(item)
            for item in self.contour_items:  # NEW: Also bring contours to front
                self.canvas.tag_raise(item)
    
    def zoom_image(self, factor):
        """Zoom the image while preserving measurement lines"""
        if self.original_image:
            self.zoom_level *= factor
            self.zoom_level = max(0.1, min(10.0, self.zoom_level))
            
            new_width = int(self.original_image.width * self.zoom_level)
            new_height = int(self.original_image.height * self.zoom_level)
            
            resized_image = self.original_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            self.photo = ImageTk.PhotoImage(resized_image)
            self.display_image()
    
    def reset_zoom(self):
        """Reset zoom to original size"""
        self.zoom_level = 1.0
        if self.original_image:
            self.photo = ImageTk.PhotoImage(self.original_image)
            self.display_image()
    
    def fit_to_window(self):
        """Fit image to window while preserving measurements"""
        if self.original_image:
            # Simple fit - reset to original size
            self.reset_zoom()
    
    def draw_measurement_line(self, start_x, start_y, end_x, end_y, color, width=2, text="", measurement_id=None):
        """Draw a measurement line and store the reference"""
        line = self.canvas.create_line(start_x, start_y, end_x, end_y, 
                                     fill=color, width=width, tags="measurement")
        self.measurement_items.append(line)
        label_item = None
        if text and measurement_id is not None:
            label_x = (start_x + end_x) / 2
            label_y = (start_y + end_y) / 2
            label_item = self.canvas.create_text(label_x, label_y, text=str(measurement_id), fill="black", 
                                              font=('Arial', 10, 'bold'), tags="measurement")
            self.measurement_items.append(label_item)
        return line, label_item  # Return both


    def draw_contour(self, contour, color="cyan", width=2, zoom_level=1.0):
        """Draw OpenCV contour on canvas with zoom transformation"""
        if contour is None or len(contour) == 0:
            return None
            
        try:
            # Transform contour points for current zoom level
            points = []
            for point in contour:
                if len(point) > 0 and len(point[0]) == 2:
                    x = point[0][0] * zoom_level
                    y = point[0][1] * zoom_level
                    points.extend([x, y])
            
            if len(points) < 6:  # Need at least 3 points for a polygon
                return None
                
            # Create polygon on canvas
            contour_id = self.canvas.create_polygon(
                points, 
                outline=color, 
                fill='', 
                width=width, 
                smooth=True,
                tags="contour"
            )
            self.contour_items.append(contour_id)
            return contour_id
            
        except Exception as e:
            print(f"Error drawing contour: {e}")
            return None
    
    def draw_confidence_indicator(self, x, y, confidence, size=20):
        """Draw confidence indicator near contour"""
        if confidence > 0.7:
            color = "#00FF00"  # Green
        elif confidence > 0.4:
            color = "#FFA500"  # Orange  
        else:
            color = "#FF0000"  # Red
            
        # Draw confidence circle
        indicator = self.canvas.create_oval(
            x-size, y-size, x+size, y+size,
            fill=color, outline="black", width=1,
            tags="confidence"
        )
        self.contour_items.append(indicator)
        
        # Add confidence text
        text = self.canvas.create_text(
            x, y, text=f"{confidence:.0%}",
            fill="white", font=('Arial', 8, 'bold'),
            tags="confidence"
        )
        self.contour_items.append(text)
        
        return indicator
    
    def clear_contours(self):
        """Clear all OpenCV contours from canvas"""
        for item in self.contour_items:
            self.canvas.delete(item)
        self.contour_items = []
    
    def clear_measurements(self):
        """Clear all measurement lines and contours from canvas"""
        for item in self.measurement_items:
            self.canvas.delete(item)
        self.measurement_items = []
        self.clear_contours()  # NEW: Also clear contours
        

class ExportDataFrame(ttk.Frame):
    """Simplified export data frame for sidebar"""
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.setup_frame()
    
    def setup_frame(self):
        export_card = ttk.LabelFrame(self, text="💾 Export Data", padding=10)
        export_card.pack(fill=tk.X)
        
        # Simple export buttons only
        export_btn = ttk.Button(export_card, text="Export to CSV", 
                               command=self.controller.export_data)
        export_btn.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(export_card, text="Save Annotated Image", 
                  command=self.controller.save_annotated_image).pack(fill=tk.X)


class TableDisplayFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.column_vars = {}
        self.setup_frame()

    def setup_frame(self):
        table_display_card = ttk.LabelFrame(self, text="📊 Table Display", padding=15)
        table_display_card.pack(fill=tk.BOTH, expand=True)
        # Create empty visibility frame (will populate later)
        self.visibility_frame = ttk.LabelFrame(table_display_card, text="Column Visibility", padding=5)
        self.visibility_frame.pack(fill=tk.BOTH, expand=True)

    def update_column_visibility_controls(self, columns):
        """Populate visibility checkboxes AFTER table columns are known"""
        # Clear existing widgets
        for widget in self.visibility_frame.winfo_children():
            widget.destroy()

        self.column_vars.clear()

        # Create 2-column layout
        main_container = ttk.Frame(self.visibility_frame)
        main_container.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        left_column = ttk.Frame(main_container)
        left_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        right_column = ttk.Frame(main_container)
        right_column.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Split columns into two halves
        mid = (len(columns) + 1) // 2
        left_cols = columns[:mid]
        right_cols = columns[mid:]

        # Add checkboxes
        for col in left_cols:
            var = tk.BooleanVar(value=True)
            self.column_vars[col] = var
            cb = ttk.Checkbutton(left_column, text=col, variable=var,
                                command=lambda c=col: self.controller.toggle_column_visibility(c))
            cb.pack(anchor=tk.W, pady=1)

        for col in right_cols:
            var = tk.BooleanVar(value=True)
            self.column_vars[col] = var
            cb = ttk.Checkbutton(right_column, text=col, variable=var,
                                command=lambda c=col: self.controller.toggle_column_visibility(c))
            cb.pack(anchor=tk.W, pady=1)
  
    def setup_column_visibility(self, parent):
        visibility_frame = ttk.LabelFrame(parent, text="Column Visibility", padding=5)
        visibility_frame.pack(fill=tk.BOTH, expand=True)
    
        # Get ALL actual table columns
        all_columns = list(self.controller.data_table["columns"])
        
        self.column_vars = {}
    
        # Create main container with 2 columns
        container = ttk.Frame(visibility_frame)
        container.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
    
        left_column = ttk.Frame(container)
        left_column.pack(side=tk.LEFT, fill=tk.Y, expand=True)
        right_column = ttk.Frame(container)
        right_column.pack(side=tk.RIGHT, fill=tk.Y, expand=True)
    
        # Split columns into two lists: left and right
        mid = (len(all_columns) + 1) // 2  # Ceiling division for odd number of columns
        left_cols = all_columns[:mid]
        right_cols = all_columns[mid:]
    
        # Add checkboxes to left column
        for col in left_cols:
            var = tk.BooleanVar(value=True)
            self.column_vars[col] = var
            cb = ttk.Checkbutton(
                left_column, text=col, variable=var,
                command=lambda c=col: self.controller.toggle_column_visibility(c)
            )
            cb.pack(anchor=tk.W, pady=1)
    
        # Add checkboxes to right column
        for col in right_cols:
            var = tk.BooleanVar(value=True)
            self.column_vars[col] = var
            cb = ttk.Checkbutton(
                right_column, text=col, variable=var,
                command=lambda c=col: self.controller.toggle_column_visibility(c)
            )
            cb.pack(anchor=tk.W, pady=1)

class DisplayOptionsFrame(ttk.Frame):
    """Display options frame with color selection"""
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.setup_frame()
    
    def setup_frame(self):
        vis_card = ttk.LabelFrame(self, text="🎨 Display Options", padding=10)
        vis_card.pack(fill=tk.X, pady=(0, 10))
        
        # Show labels option
        self.show_labels = tk.BooleanVar(value=True)
        ttk.Checkbutton(vis_card, text="Show Measurement Labels", 
                       variable=self.show_labels).pack(anchor=tk.W, pady=(0, 10))
        
        # Measurement Colors Container
        colors_frame = ttk.LabelFrame(vis_card, text="Measurement Colors", padding=5)
        colors_frame.pack(fill=tk.X)
        
        # Color selection frames
        self.setup_color_selection(colors_frame)
    
    def setup_color_selection(self, parent):
        # Create a scrollable container using Canvas + Scrollbar
        canvas_container = ttk.Frame(parent)
        canvas_container.pack(fill=tk.BOTH, expand=True)
    
        # Canvas and vertical scrollbar
        canvas = tk.Canvas(canvas_container, highlightthickness=0)
        v_scrollbar = ttk.Scrollbar(canvas_container, orient=tk.VERTICAL, command=canvas.yview)
        canvas.configure(yscrollcommand=v_scrollbar.set)
    
        # Inner frame to hold color widgets
        colors_inner = ttk.Frame(canvas)
    
        # Bind inner frame to update scroll region
        colors_inner.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
    
        # Embed inner frame in canvas
        canvas.create_window((0, 0), window=colors_inner, anchor="nw")
    
        # Pack canvas and scrollbar
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
        # Optional: Enable mouse wheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind("<MouseWheel>", _on_mousewheel)
        colors_inner.bind("<MouseWheel>", _on_mousewheel)
    
        # Define color options
        colors = [
            ("1st Dim:", "dim1_color", "red"),
            ("2nd Dim:", "dim2_color", "green"),
            ("3rd Dim:", "dim3_color", "blue"),
            ("4th Dim:", "dim4_color", "orange"),
            ("Area:", "area_color", "purple")
        ]
    
        # Add color pickers to the scrollable inner frame
        for label, attr_name, default_color in colors:
            frame = ttk.Frame(colors_inner)
            frame.pack(fill=tk.X, pady=2)
            ttk.Label(frame, text=label, width=8).pack(side=tk.LEFT)
            color_var = tk.StringVar(value=default_color)
            setattr(self, f"{attr_name}_var", color_var)
            combo = ttk.Combobox(
                frame,
                textvariable=color_var,
                values=["red", "green", "blue", "orange", "purple", "yellow", "cyan", "magenta"],
                state="readonly",
                width=10
            )
            combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
            combo.bind('<<ComboboxSelected>>', self.controller.update_colors)

class ImageMeasurementTab(ttk.Frame):
    """The complete image measurement tool as a tab - UPDATED WITH OPENCV"""
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.setup_tab()
    
    def setup_tab(self):
        # Initialize managers
        self.measurement_manager = MeasurementManager()
        self.canvas_manager = None
        
        # Measurement type management
        self.measurement_type = tk.StringVar(value="one_distance")
        self.measurement_name_1st = "Length"
        self.measurement_name_2nd = "Width"
        
        # Area method selection
        self.area_method = tk.StringVar(value="region")  # default to region
        self.area_method_frame = None  # will hold the frame reference
        
        # Measurement colors
        self.dim1_color = "red"
        self.dim2_color = "green"
        self.dim3_color = "blue"
        self.dim4_color = "orange"
        self.area_color = "purple"
        
        # Current state
        self.measurement_mode = None
        self.current_line_color = "red"
        
        # Initialize OpenCV detector
        self.particle_detector = ParticleDetector()
        self.auto_detection_enabled = False
        
        self.pen_points = []          # stores raw points during pen drawing
        self.pen_line_id = None       # canvas ID for temporary pen path
        
        self.polygon_points = []          # stores clicked vertices
        self.polygon_line_ids = []        # stores temporary line segments
        self.polygon_final_id = None      # final filled polygon (if drawn)
        
        # Setup UI
        self.setup_ui()
        
    def setup_ui(self):
        # Main content area
        self.content_frame = ttk.Frame(self)
        self.content_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        # Three-column layout
        self.setup_sidebar()      # Left column
        self.setup_control_panel() # Middle column  
        self.setup_display_panel() # Right column
        
    def setup_sidebar(self):
        """Sidebar with CORRECTED frame order"""
        self.sidebar = ttk.Frame(self.content_frame, width=220)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        self.sidebar.pack_propagate(False)
        
        # 1. File Management (top)
        self.setup_file_card()
        
        # 2. Export Data (under File Management)
        self.export_data_frame = ExportDataFrame(self.sidebar, self)
        self.export_data_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 3. Measurement Tools
        self.setup_tools_card()
        
    def setup_file_card(self):
        file_card = ttk.LabelFrame(self.sidebar, text="📁 File Management", padding=10)
        file_card.pack(fill=tk.X, pady=(0, 10))
        
        upload_btn = ttk.Button(file_card, text="Upload Image", command=self.load_image)
        upload_btn.pack(fill=tk.X, pady=(0, 8))
        
        self.file_info_frame = ttk.Frame(file_card)
        self.file_info_frame.pack(fill=tk.X)
        
        self.file_icon = tk.Label(self.file_info_frame, text="📄", font=('Segoe UI', 12))
        self.file_icon.pack(side=tk.LEFT, padx=(0, 5))
        
        self.file_label = tk.Label(self.file_info_frame, text="No file selected", 
                                  font=('Segoe UI', 9), foreground='#666666')
        self.file_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
    def setup_tools_card(self):
        tools_card = ttk.LabelFrame(self.sidebar, text="🛠️ Measurement Tools", padding=10)
        tools_card.pack(fill=tk.X, pady=(0, 10))
        
        self.setup_measurement_type_selector(tools_card)
        self.setup_opencv_controls(tools_card)  # NEW: OpenCV controls
        self.setup_zoom_controls(tools_card)

        # Area Measurement Method Frame (initially hidden)
        self.area_method_frame = ttk.LabelFrame(tools_card, text="Area Measurement Method", padding=10)
        
        area_methods = [
            ("Pen Selection", "pen"),
            ("Region Selection", "region"),
            ("Polygon Drawing", "polygon"),
            ("Auto Detection", "auto")
        ]
        
        for text, value in area_methods:
            ttk.Radiobutton(
                self.area_method_frame,
                text=text,
                variable=self.area_method,
                value=value
            ).pack(anchor=tk.W, pady=2)
        
        # Do NOT pack it yet — we’ll show/hide dynamically

    def setup_opencv_controls(self, parent):
        """Add OpenCV detection controls with parameter tuning"""
        opencv_frame = ttk.LabelFrame(parent, text="🔍 Auto-Detection", padding=5)
        opencv_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Auto-detect button
        btn_frame = ttk.Frame(opencv_frame)
        btn_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.auto_detect_btn = ttk.Button(btn_frame, text="Auto-Detect Particle", 
                                         command=self.auto_detect_current)
        self.auto_detect_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        # Parameter tuning button
        self.tune_params_btn = ttk.Button(btn_frame, text="Tune Parameters", 
                                         command=self.open_parameter_tuning)
        self.tune_params_btn.pack(side=tk.RIGHT)
        
        # Detection method selector
        method_frame = ttk.Frame(opencv_frame)
        method_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(method_frame, text="Method:").pack(side=tk.LEFT)
        self.detect_method = tk.StringVar(value="Edge Detection")
        method_combo = ttk.Combobox(method_frame, textvariable=self.detect_method,
                                   values=["Edge Detection", "Threshold", "Watershed"],
                                   state="readonly", width=12)
        method_combo.pack(side=tk.RIGHT)
        method_combo.bind('<<ComboboxSelected>>', self.on_detect_method_change)
        
        # Auto-detect toggle and preset selector
        settings_frame = ttk.Frame(opencv_frame)
        settings_frame.pack(fill=tk.X, pady=2)
        
        self.auto_detect_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(settings_frame, text="Auto-detect", 
                       variable=self.auto_detect_var).pack(side=tk.LEFT)
        
        # Preset selector
        ttk.Label(settings_frame, text="Preset:").pack(side=tk.LEFT, padx=(20, 5))
        self.preset_var = tk.StringVar(value="Default")
        preset_combo = ttk.Combobox(settings_frame, textvariable=self.preset_var,
                                   values=["Default", "High Sensitivity", "Low Noise", "Custom"],
                                   state="readonly", width=12)
        preset_combo.pack(side=tk.LEFT)
        preset_combo.bind('<<ComboboxSelected>>', self.on_preset_change)
    
    def setup_measurement_type_selector(self, parent):
        type_frame = ttk.Frame(parent)
        type_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(type_frame, text="Measurement Type:").pack(anchor=tk.W)
        
        type_options = ttk.Frame(type_frame)
        type_options.pack(fill=tk.X, pady=5)
        
        types = [
            ("One Distance", "one_distance"),
            ("Two Distances", "two_distances"),
            ("Area Only", "area_only"),
            ("Area + Two Distances", "area_with_two")
        ]
                
        for text, value in types:
            ttk.Radiobutton(type_options, text=text, 
                           variable=self.measurement_type, value=value,
                           command=self.update_measurement_buttons).pack(anchor=tk.W, pady=2)

    def setup_zoom_controls(self, parent):
        zoom_frame = ttk.Frame(parent)
        zoom_frame.pack(fill=tk.X)
        
        zoom_btn_frame = ttk.Frame(zoom_frame)
        zoom_btn_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(zoom_btn_frame, text="Zoom In", 
                  command=lambda: self.zoom_image(1.2)).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 2))
        ttk.Button(zoom_btn_frame, text="Zoom Out", 
                  command=lambda: self.zoom_image(0.8)).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(2, 0))
        
        view_btn_frame = ttk.Frame(zoom_frame)
        view_btn_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(view_btn_frame, text="Fit Window", 
                  command=self.fit_to_window).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 2))
        ttk.Button(view_btn_frame, text="Reset Zoom", 
                  command=self.reset_zoom).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(2, 0))

    def setup_control_panel(self):
        """Control panel with CORRECTED frame order"""
        self.control_panel = ttk.Frame(self.content_frame, width=250)
        self.control_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        self.control_panel.pack_propagate(False)
        
        # 1. Calibration (top)
        self.setup_calibration_card()
        
        # 2. Measurements
        self.setup_measurements_card()
        
        # 3. Table Display (under Measurements)
        self.table_display_frame = TableDisplayFrame(self.control_panel, self)
        self.table_display_frame.pack(fill=tk.BOTH, expand=True)
        
        # ✅ 4. Display Options — MOVED HERE
        self.display_options_frame = DisplayOptionsFrame(self.control_panel, self)
        self.display_options_frame.pack(fill=tk.X, pady=(10, 0))  # Add top padding for separation
        
    def setup_calibration_card(self):
        calib_card = ttk.LabelFrame(self.control_panel, text="📏 Calibration", padding=15)
        calib_card.pack(fill=tk.X, pady=(0, 10))
        
        scale_frame = ttk.Frame(calib_card)
        scale_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(scale_frame, text="Scale Factor:", font=('Segoe UI', 10, 'bold')).pack(anchor=tk.W)
        
        scale_input_frame = ttk.Frame(scale_frame)
        scale_input_frame.pack(fill=tk.X, pady=5)
        
        self.scale_var = tk.StringVar(value="1.0")
        scale_entry = ttk.Entry(scale_input_frame, textvariable=self.scale_var, font=('Segoe UI', 10))
        scale_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.unit_var = tk.StringVar(value="pixels")
        unit_combo = ttk.Combobox(scale_input_frame, textvariable=self.unit_var,
                                 values=["pixels", "mm", "cm", "inches"], state="readonly", width=8)
        unit_combo.pack(side=tk.RIGHT, padx=(5, 0))
        
        calib_btn = ttk.Button(calib_card, text="Set Scale from Measurement", command=self.start_calibration)
        calib_btn.pack(fill=tk.X, pady=(0, 5))
        
        apply_btn = ttk.Button(calib_card, text="Apply Scale Factor", command=self.apply_scale)
        apply_btn.pack(fill=tk.X)
        
        self.scale_display = tk.Label(calib_card, text="Current: 1.0 px/unit", 
                                     font=('Segoe UI', 9), foreground='#0078D4')
        self.scale_display.pack(pady=(10, 0))
        
    def setup_measurements_card(self):
        stats_card = ttk.LabelFrame(self.control_panel, text="📊 Measurements", padding=15)
        stats_card.pack(fill=tk.X, pady=(0, 10))
        
        # Create 2-column layout for statistics
        stats_container = ttk.Frame(stats_card)
        stats_container.pack(fill=tk.X)
        
        # Left column for Length statistics
        left_column = ttk.Frame(stats_container)
        left_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Right column for Width statistics
        right_column = ttk.Frame(stats_container)
        right_column.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Length statistics
        tk.Label(left_column, text="Length Statistics", font=('Segoe UI', 10, 'bold')).pack(anchor=tk.W, pady=(0, 5))
        
        self.l_count = tk.Label(left_column, text="L. Count: 0", font=('Segoe UI', 9))
        self.l_count.pack(anchor=tk.W)
        
        self.l_min = tk.Label(left_column, text="L. Min: --", font=('Segoe UI', 9))
        self.l_min.pack(anchor=tk.W)
        
        self.l_max = tk.Label(left_column, text="L. Max: --", font=('Segoe UI', 9))
        self.l_max.pack(anchor=tk.W)
        
        self.l_avg = tk.Label(left_column, text="L. Avg: --", font=('Segoe UI', 9))
        self.l_avg.pack(anchor=tk.W)
        
        # Width statistics
        tk.Label(right_column, text="Width Statistics", font=('Segoe UI', 10, 'bold')).pack(anchor=tk.W, pady=(0, 5))
        
        self.w_count = tk.Label(right_column, text="W. Count: 0", font=('Segoe UI', 9))
        self.w_count.pack(anchor=tk.W)
        
        self.w_min = tk.Label(right_column, text="W. Min: --", font=('Segoe UI', 9))
        self.w_min.pack(anchor=tk.W)
        
        self.w_max = tk.Label(right_column, text="W. Max: --", font=('Segoe UI', 9))
        self.w_max.pack(anchor=tk.W)
        
        self.w_avg = tk.Label(right_column, text="W. Avg: --", font=('Segoe UI', 9))
        self.w_avg.pack(anchor=tk.W)

    def setup_display_panel(self):
        self.display_panel = ttk.Frame(self.content_frame)
        self.display_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.setup_image_display()
        self.setup_data_table()
               
        # ✅ NOW update column visibility controls
        all_columns = list(self.data_table["columns"])
        self.table_display_frame.update_column_visibility_controls(all_columns)
        
    def setup_image_display(self):
        image_card = ttk.LabelFrame(self.display_panel, text="🖼️ Image Viewer", padding=10)
        image_card.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        toolbar = ttk.Frame(image_card)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        self.zoom_label = tk.Label(toolbar, text="100%", font=('Segoe UI', 9))
        self.zoom_label.pack(side=tk.RIGHT)
        
        canvas_frame = ttk.Frame(image_card)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create canvas and initialize canvas manager
        canvas = tk.Canvas(canvas_frame, bg='#f5f5f5', highlightthickness=1, 
                          highlightbackground='#e1e1e1', cursor="crosshair")
        self.canvas_manager = CanvasManager(canvas)
        
        v_scroll = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=canvas.yview)
        h_scroll = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=canvas.xview)
        
        canvas.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        canvas.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')
        
        canvas_frame.columnconfigure(0, weight=1)
        canvas_frame.rowconfigure(0, weight=1)
        
        # Bind mouse events
        canvas.bind("<ButtonPress-1>", self.on_canvas_click)
        canvas.bind("<B1-Motion>", self.on_canvas_drag)
        canvas.bind("<ButtonRelease-1>", self.on_canvas_release)
        canvas.bind("<Motion>", self.on_canvas_motion)
        canvas.bind("<MouseWheel>", self.on_mouse_wheel)
        canvas.bind("<Double-Button-1>", self.on_canvas_double_click)
        
    def setup_data_table(self):
        table_card = ttk.LabelFrame(self.display_panel, text="📋 Measurement Data", padding=10)
        table_card.pack(fill=tk.BOTH, expand=True)
        
        # Controls frame with measurement buttons AND table width controls
        controls_frame = ttk.Frame(table_card)
        controls_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Measurement buttons
        self.btn_add_length = ttk.Button(controls_frame, text="Add Length", 
                                        command=self.start_length_measurement, state="disabled")
        self.btn_add_length.pack(side=tk.LEFT, padx=(0, 5))
        
        self.btn_add_width = ttk.Button(controls_frame, text="Add Width", 
                                       command=self.start_width_measurement, state="disabled")
        self.btn_add_width.pack(side=tk.LEFT, padx=5)
        
        self.btn_area = ttk.Button(controls_frame, text="Area", 
                                  command=self.start_area_measurement, state="disabled")
        self.btn_area.pack(side=tk.LEFT, padx=5)
        
        self.btn_delete = ttk.Button(controls_frame, text="Delete Selected", 
                                    command=self.delete_selected_measurement)
        self.btn_delete.pack(side=tk.LEFT, padx=5)
        
        self.btn_clear_all = ttk.Button(controls_frame, text="Clear All Measurements", 
                                       command=self.clear_measurements)
        self.btn_clear_all.pack(side=tk.LEFT, padx=5)
        
        # Table width controls (at the same level)
        width_frame = ttk.Frame(controls_frame)
        width_frame.pack(side=tk.LEFT, padx=(20, 0))
        
        ttk.Label(width_frame, text="Width:").pack(side=tk.LEFT)
        
        self.table_width_var = tk.StringVar(value="800")
        width_entry = ttk.Entry(width_frame, textvariable=self.table_width_var, width=6)
        width_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(width_frame, text="▲", width=3, 
                  command=self.increase_table_width).pack(side=tk.LEFT, padx=1)
        ttk.Button(width_frame, text="▼", width=3,
                  command=self.decrease_table_width).pack(side=tk.LEFT, padx=1)
        
        ttk.Button(width_frame, text="Apply", 
                  command=self.apply_table_width).pack(side=tk.LEFT, padx=5)
        
        # Data table
        self.setup_measurement_table(table_card)

    def setup_measurement_table(self, parent):
        """Setup measurement table with enhanced columns for OpenCV results"""
        table_container = ttk.Frame(parent)
        table_container.pack(fill=tk.BOTH, expand=True)
    
        # ENHANCED column structure with OpenCV results
        columns = (
            "ID", "L. start X", "L. start Y", "L. End X", "L. End Y", 
            "Length (px)", "Length (unit)", "W. start X", "W. start Y", 
            "W. End X", "W. End Y", "Width (px)", "Width (unit)", 
            # NEW: Auto-detection columns
            "Auto Area (px)", "Auto Area (unit)", "Major Axis", "Minor Axis", 
            "Confidence", "Detection Method"
        )
    
        # Create a frame to hold the Treeview and scrollbars
        treeview_frame = ttk.Frame(table_container)
        treeview_frame.pack(fill=tk.BOTH, expand=True)
    
        # Create Treeview
        self.data_table = ttk.Treeview(treeview_frame, columns=columns, show="headings")
    
        # Configure columns with widths
        column_configs = [
            ("ID", 50), 
            ("L. start X", 80), ("L. start Y", 80), ("L. End X", 80), ("L. End Y", 80),
            ("Length (px)", 90), ("Length (unit)", 90), 
            ("W. start X", 80), ("W. start Y", 80), ("W. End X", 80), ("W. End Y", 80),
            ("Width (px)", 90), ("Width (unit)", 90),
            # NEW: Auto-detection columns
            ("Auto Area (px)", 100), ("Auto Area (unit)", 100),
            ("Major Axis", 80), ("Minor Axis", 80),
            ("Confidence", 80), ("Detection Method", 100)
        ]
        for col, width in column_configs:
            self.data_table.heading(col, text=col)
            self.data_table.column(col, width=width, minwidth=50)
    
        # Add right-click context menu for auto-detection
        self.setup_table_context_menu()
    
        # Create scrollbars
        v_scroll = ttk.Scrollbar(treeview_frame, orient=tk.VERTICAL, command=self.data_table.yview)
        h_scroll = ttk.Scrollbar(treeview_frame, orient=tk.HORIZONTAL, command=self.data_table.xview)
    
        # Configure Treeview to use scrollbars
        self.data_table.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
    
        # Grid layout for precise placement
        self.data_table.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')
    
        # Configure grid weights so the Treeview expands
        treeview_frame.columnconfigure(0, weight=1)
        treeview_frame.rowconfigure(0, weight=1)
    
        # Bind selection event
        self.data_table.bind('<<TreeviewSelect>>', self.on_table_selection)
    
    def setup_table_context_menu(self):
        """Add right-click context menu for table rows"""
        self.table_menu = tk.Menu(self.data_table, tearoff=0)
        self.table_menu.add_command(label="Run Auto-Detection", command=self.auto_detect_selected)
        self.table_menu.add_command(label="Clear Detection Results", command=self.clear_detection_selected)
        self.table_menu.add_separator()
        self.table_menu.add_command(label="View Detection Details", command=self.view_detection_details)
        
        self.data_table.bind("<Button-3>", self.show_table_context_menu)
    
    def show_table_context_menu(self, event):
        """Show context menu on right-click"""
        item = self.data_table.identify_row(event.y)
        if item:
            self.data_table.selection_set(item)
            self.table_menu.post(event.x_root, event.y_root)
    
    def view_detection_details(self):
        """Show detailed detection information for selected row"""
        selected = self.data_table.selection()
        if not selected:
            messagebox.showinfo("Info", "Please select a measurement first")
            return
        
        item = selected[0]
        values = self.data_table.item(item)['values']
        measurement_id = values[0]
        
        # Find the measurement
        measurement = None
        for m in self.measurement_manager.measurements:
            if m['id'] == measurement_id:
                measurement = m
                break
        
        if not measurement or 'auto_area_px' not in measurement:
            messagebox.showinfo("Info", "No auto-detection data available for this measurement")
            return
        
        # Create details dialog
        details = f"""Detection Details for Measurement #{measurement_id}

Manual Measurements:
- Length: {measurement['length_px']:.2f} px
- Width: {measurement.get('width_px', 'N/A')} px

Auto-Detection Results:
- Area: {measurement['auto_area_px']:.2f} px²
- Major Axis: {measurement.get('major_axis', 'N/A'):.2f} px
- Minor Axis: {measurement.get('minor_axis', 'N/A'):.2f} px
- Confidence: {measurement.get('detection_confidence', 0):.1%}
- Method: {measurement.get('detection_method', 'N/A')}

Shape Properties:
- Solidity: {measurement.get('solidity', 'N/A'):.3f}
- Circularity: {measurement.get('circularity', 'N/A'):.3f}
"""
        
        messagebox.showinfo(f"Detection Details - ID {measurement_id}", details)
    
    def auto_detect_selected(self):
        """Run auto-detection on selected table row"""
        selected = self.data_table.selection()
        if selected:
            item = selected[0]
            values = self.data_table.item(item)['values']
            measurement_id = values[0]
            
            # Find the measurement
            measurement = None
            for m in self.measurement_manager.measurements:
                if m['id'] == measurement_id:
                    measurement = m
                    break
            
            if measurement:
                self.run_particle_detection(measurement)
    
    def clear_detection_selected(self):
        """Clear detection results from selected row"""
        selected = self.data_table.selection()
        if selected:
            item = selected[0]
            values = self.data_table.item(item)['values']
            measurement_id = values[0]
            
            # Clear detection data from measurement
            for measurement in self.measurement_manager.measurements:
                if measurement['id'] == measurement_id:
                    if 'auto_area_px' in measurement:
                        del measurement['auto_area_px']
                    if 'auto_area_units' in measurement:
                        del measurement['auto_area_units']
                    if 'major_axis' in measurement:
                        del measurement['major_axis']
                    if 'minor_axis' in measurement:
                        del measurement['minor_axis']
                    if 'detection_confidence' in measurement:
                        del measurement['detection_confidence']
                    if 'detection_method' in measurement:
                        del measurement['detection_method']
                    break
            
            # Update table
            self.update_measurement_in_table(measurement_id)
            self.canvas_manager.clear_contours()
    
    def on_table_selection(self, event):
        """When table row is selected, highlight corresponding visualization"""
        selected = self.data_table.selection()
        if selected:
            # Could add highlighting of selected measurement here
            pass

    # OpenCV integration methods
    def open_parameter_tuning(self):
        """Open the parameter tuning dialog"""
        try:
            # Map UI method names to detector method names
            method_map = {
                "Edge Detection": "edge",
                "Threshold": "threshold",
                "Watershed": "watershed"
            }
            current_method = method_map.get(self.detect_method.get(), "edge")
            
            dialog = DetectionParametersDialog(self, self.particle_detector, current_method)
            self.wait_window(dialog)
            
            # Update method if changed in dialog
            if dialog.method_var.get() != current_method:
                reverse_map = {v: k for k, v in method_map.items()}
                self.detect_method.set(reverse_map.get(dialog.method_var.get(), "Edge Detection"))
                
        except Exception as e:
            messagebox.showerror("Error", f"Could not open parameter dialog:\n{str(e)}")
    
    def on_detect_method_change(self, event):
        """Update detection method in detector"""
        method_map = {
            "Edge Detection": "edge",
            "Threshold": "threshold", 
            "Watershed": "watershed"
        }
        self.particle_detector.current_method = method_map.get(self.detect_method.get(), "edge")
    
    def on_preset_change(self, event):
        """Load parameter preset"""
        preset = self.preset_var.get()
        if preset == "Default":
            self.load_default_parameters()
        elif preset == "High Sensitivity":
            self.load_high_sensitivity_preset()
        elif preset == "Low Noise":
            self.load_low_noise_preset()
        # Custom would load from saved presets
    
    def load_default_parameters(self):
        """Load default parameter preset"""
        # This would reset all parameters to defaults
        self.particle_detector.parameters = {
            'edge': {'lower_threshold': 30, 'upper_threshold': 150, 'blur_kernel': 5, 'morph_kernel': 3, 'min_area': 100},
            'threshold': {'block_size': 11, 'constant': 2, 'open_iterations': 1, 'close_iterations': 1, 'min_area': 100},
            'watershed': {'distance_threshold': 0.7, 'open_iterations': 2, 'dilate_iterations': 3, 'min_marker_size': 50}
        }
    
    def load_high_sensitivity_preset(self):
        """Load high sensitivity preset (detects smaller/weaker particles)"""
        self.particle_detector.parameters['edge'].update({
            'lower_threshold': 20,
            'upper_threshold': 100,
            'min_area': 50
        })
    
    def load_low_noise_preset(self):
        """Load low noise preset (reduces false detections)"""
        self.particle_detector.parameters['edge'].update({
            'lower_threshold': 50,
            'upper_threshold': 200,
            'min_area': 200,
            'blur_kernel': 7
        })
    
    def auto_detect_current(self):
        """Auto-detect particle for the latest measurement"""
        if not self.measurement_manager.measurements:
            messagebox.showinfo("Info", "No measurements available for detection")
            return
        
        # Get the latest measurement with both length and width
        latest_measurement = None
        for measurement in reversed(self.measurement_manager.measurements):
            if measurement['length_px'] is not None and measurement['width_px'] is not None:
                latest_measurement = measurement
                break
        
        if not latest_measurement:
            messagebox.showinfo("Info", "Please complete both length and width measurements first")
            return
        
        self.run_particle_detection(latest_measurement)
    
    def run_particle_detection(self, measurement):
        """Run OpenCV detection on a measurement"""
        if not self.canvas_manager.original_image:
            messagebox.showerror("Error", "No image loaded")
            return
        
        try:
            # Create length and width line data
            length_line = {
                'start_x': measurement['l_start_x'],
                'start_y': measurement['l_start_y'], 
                'end_x': measurement['l_end_x'],
                'end_y': measurement['l_end_y']
            }
            
            width_line = {
                'start_x': measurement['w_start_x'],
                'start_y': measurement['w_start_y'],
                'end_x': measurement['w_end_x'], 
                'end_y': measurement['w_end_y']
            }
            
            # Run detection
            results = self.particle_detector.detect_particle(
                self.canvas_manager.original_image, length_line, width_line
            )
            
            if results:
                self.display_detection_results(measurement['id'], results)
            else:
                messagebox.showwarning("Detection Failed", 
                                     "Could not detect particle. Try adjusting the detection method.")
                
        except Exception as e:
            messagebox.showerror("Detection Error", f"Auto-detection failed:\n{str(e)}")
    
    def display_detection_results(self, measurement_id, results):
        """Display OpenCV detection results"""
        # Draw contour on canvas
        if results['contour_canvas'] is not None:
            self.draw_detection_contour(results['contour_canvas'], results['confidence'])
        
        # Update measurement in table
        self.update_measurement_with_detection(measurement_id, results)
        
        # Show confidence feedback
        confidence = results['confidence']
        if confidence > 0.7:
            status = "High confidence"
            color = "green"
        elif confidence > 0.4:
            status = "Medium confidence" 
            color = "orange"
        else:
            status = "Low confidence"
            color = "red"
        
        messagebox.showinfo("Detection Complete", 
                          f"Particle detected with {status} ({confidence:.1%})\n"
                          f"Area: {results['area_px']:.1f} px²\n"
                          f"Major Axis: {results['major_axis_px']:.1f} px")
    
    def draw_detection_contour(self, contour, confidence):
        """Draw the detected contour on canvas"""
        if contour is None:
            return
        
        # Convert contour to list of points
        points = []
        for point in contour:
            points.extend([point[0][0], point[0][1]])
        
        # Choose color based on confidence
        if confidence > 0.7:
            color = "#00FF00"  # Green
        elif confidence > 0.4:
            color = "#FFA500"  # Orange  
        else:
            color = "#FF0000"  # Red
        
        # Draw contour
        contour_id = self.canvas_manager.canvas.create_polygon(
            points, outline=color, fill='', width=2, smooth=True
        )
        self.canvas_manager.measurement_items.append(contour_id)
    
    def update_measurement_with_detection(self, measurement_id, results):
        """Update measurement with OpenCV detection results"""
        # Add to measurement manager
        self.measurement_manager.add_auto_detection_data(measurement_id, results)
        
        # Update table display
        self.update_measurement_in_table(measurement_id)
        
        # Draw visualization
        self.draw_detection_visualization(measurement_id, results)
    
    def update_measurement_in_table(self, measurement_id):
        """Update a specific measurement in the table"""
        # Find the measurement
        measurement = None
        for m in self.measurement_manager.measurements:
            if m['id'] == measurement_id:
                measurement = m
                break
        
        if not measurement:
            return
        
        # Find and update the table row
        for item in self.data_table.get_children():
            values = self.data_table.item(item)['values']
            if values[0] == measurement_id:
                new_values = self.measurement_to_table_values(measurement)
                self.data_table.item(item, values=new_values)
                break
    
    def measurement_to_table_values(self, measurement):
        """Convert measurement to table row values - ENHANCED"""
        # Calculate unit values if scale factor is set
        scale = self.measurement_manager.scale_factor
        unit = self.measurement_manager.unit
        
        length_units = measurement['length_px'] / scale if scale > 0 else measurement['length_px']
        width_units = measurement['width_px'] / scale if scale > 0 and measurement['width_px'] else 0
        
        auto_area_units = (measurement.get('auto_area_px', 0) / (scale ** 2) 
                          if scale > 0 and measurement.get('auto_area_px') else 0)
        
        base_values = [
            measurement['id'],
            f"{measurement['l_start_x']:.1f}", f"{measurement['l_start_y']:.1f}",
            f"{measurement['l_end_x']:.1f}", f"{measurement['l_end_y']:.1f}",
            f"{measurement['length_px']:.2f}", f"{length_units:.2f}",
            f"{measurement.get('w_start_x', ''):.1f}" if measurement.get('w_start_x') else "",
            f"{measurement.get('w_start_y', ''):.1f}" if measurement.get('w_start_y') else "",
            f"{measurement.get('w_end_x', ''):.1f}" if measurement.get('w_end_x') else "",
            f"{measurement.get('w_end_y', ''):.1f}" if measurement.get('w_end_y') else "",
            f"{measurement.get('width_px', ''):.2f}" if measurement.get('width_px') else "",
            f"{width_units:.2f}" if measurement.get('width_px') else "",
        ]
        
        # Auto-detection values
        auto_values = [
            f"{measurement.get('auto_area_px', ''):.1f}" if measurement.get('auto_area_px') else "",
            f"{auto_area_units:.2f}" if measurement.get('auto_area_px') else "",
            f"{measurement.get('major_axis', ''):.1f}" if measurement.get('major_axis') else "",
            f"{measurement.get('minor_axis', ''):.1f}" if measurement.get('minor_axis') else "",
            f"{measurement.get('detection_confidence', ''):.1%}" if measurement.get('detection_confidence') else "",
            measurement.get('detection_method', '') or ""
        ]
        
        return base_values + auto_values
    
    def draw_detection_visualization(self, measurement_id, results):
        """Draw detection results on canvas"""
        # Clear previous contours for this measurement
        self.canvas_manager.clear_contours()
        
        # Draw the contour
        if results['contour_canvas'] is not None:
            contour_id = self.canvas_manager.draw_contour(
                results['contour_canvas'], 
                self.get_confidence_color(results['confidence']),
                3,
                self.canvas_manager.zoom_level
            )
            
            # Draw confidence indicator near the contour center
            if contour_id:
                bbox = self.canvas_manager.canvas.bbox(contour_id)
                if bbox:
                    center_x = (bbox[0] + bbox[2]) / 2
                    center_y = (bbox[1] + bbox[3]) / 2
                    self.canvas_manager.draw_confidence_indicator(
                        center_x, center_y, results['confidence']
                    )
    
    def get_confidence_color(self, confidence):
        """Get color based on confidence score"""
        if confidence > 0.7:
            return "#00FF00"  # Green
        elif confidence > 0.4:
            return "#FFA500"  # Orange
        else:
            return "#FF0000"  # Red

    # Core functionality methods
    def load_image(self):
        file_types = [("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.tif"), ("All files", "*.*")]
        
        filename = filedialog.askopenfilename(filetypes=file_types)
        if filename:
            try:
                self.canvas_manager.load_image(filename)
                self.file_label.config(text=os.path.basename(filename))
                self.clear_measurements()
                self.fit_to_window()
            except Exception as e:
                messagebox.showerror("Error", f"Could not load image:\n{str(e)}")

    def zoom_image(self, factor):
        """Zoom image - NOW WORKING"""
        self.canvas_manager.zoom_image(factor)
        self.update_zoom_display()

    def reset_zoom(self):
        """Reset zoom - NOW WORKING"""
        self.canvas_manager.reset_zoom()
        self.update_zoom_display()

    def fit_to_window(self):
        """Fit to window - NOW WORKING"""
        self.canvas_manager.fit_to_window()
        self.update_zoom_display()

    def update_zoom_display(self):
        zoom_percent = int(self.canvas_manager.zoom_level * 100)
        self.zoom_label.config(text=f"{zoom_percent}%")

    def update_measurement_buttons(self):
        measurement_type = self.measurement_type.get()
        
        self.btn_add_length.config(state="normal")
        self.btn_add_width.config(state="disabled")
        self.btn_area.config(state="disabled")
        
        self.measurement_manager.pending_length_measurement = None
        self.measurement_manager.pending_width_measurement = None
        
        if measurement_type == "one_distance":
            self.btn_add_length.config(text="Add Length")
            
        elif measurement_type == "two_distances":
            self.btn_add_length.config(text="Add Length")
            # Enable width button only if there's an incomplete measurement
            if self.measurement_manager.get_latest_incomplete_measurement():
                self.btn_add_width.config(state="normal")
            
        elif measurement_type in ("area_only", "area_with_two"):
            self.btn_area.config(state="normal")
            # Show area method frame
            if self.area_method_frame:
                self.area_method_frame.pack(fill=tk.X, pady=10)
        else:
            # Hide area method frame if not in area mode
            if self.area_method_frame and self.area_method_frame.winfo_viewable():
                self.area_method_frame.pack_forget()

    def start_length_measurement(self):
        self.measurement_mode = "length"
        self.current_line_color = self.dim1_color
        self.canvas_manager.canvas.config(cursor="crosshair")

    def start_width_measurement(self):
        if not self.measurement_manager.get_latest_incomplete_measurement():
            messagebox.showinfo("Info", "Please add length measurement first")
            return
            
        self.measurement_mode = "width"
        self.current_line_color = self.dim2_color
        self.canvas_manager.canvas.config(cursor="crosshair")

        
    def start_area_measurement(self):
        area_method = self.area_method.get()
        self.measurement_mode = "area"
        self.polygon_points = []
        self.polygon_line_ids = []
        if self.polygon_final_id:
            self.canvas_manager.canvas.delete(self.polygon_final_id)
            self.polygon_final_id = None
    
        if area_method == "polygon":
            self.canvas_manager.canvas.config(cursor="crosshair")
            # No popup — user starts clicking
        elif area_method == "pen":
            self.canvas_manager.canvas.config(cursor="pencil")
            # Handled in Step 1
        else:
            # For region/auto, handled separately
            pass

    def start_calibration(self):
        self.measurement_mode = "calibrate"
        self.canvas_manager.canvas.config(cursor="crosshair")

    # Canvas event handlers
    def on_canvas_click(self, event):
        if self.measurement_mode == "area":
            area_method = self.area_method.get()
            if area_method == "polygon":
                x = self.canvas_manager.canvas.canvasx(event.x)
                y = self.canvas_manager.canvas.canvasy(event.y)
                self.polygon_points.append((x, y))
    
                # Draw vertex point (optional)
                point_id = self.canvas_manager.canvas.create_oval(
                    x-3, y-3, x+3, y+3, fill="black", outline=""
                )
                self.polygon_line_ids.append(point_id)
    
                # Draw line to previous point (if any)
                if len(self.polygon_points) > 1:
                    x_prev, y_prev = self.polygon_points[-2]
                    line_id = self.canvas_manager.canvas.create_line(
                        x_prev, y_prev, x, y, fill=self.area_color, width=2
                    )
                    self.polygon_line_ids.append(line_id)
    
                # If user double-clicks or presses Enter, close polygon
                # We'll handle closing on double-click via <Double-Button-1>
                return

        if self.measurement_mode:
            x = self.canvas_manager.canvas.canvasx(event.x)
            y = self.canvas_manager.canvas.canvasy(event.y)
            
            self.canvas_manager.start_x = x
            self.canvas_manager.start_y = y
            
            self.canvas_manager.current_line = self.canvas_manager.canvas.create_line(
                x, y, x, y, fill=self.current_line_color, width=2)

    def on_canvas_double_click(self, event):
        if self.measurement_mode == "area" and self.area_method.get() == "polygon":
            if len(self.polygon_points) < 3:
                messagebox.showwarning("Invalid Polygon", "Please select at least 3 points.")
                self.cleanup_polygon()
                return
    
            # Close the polygon (connect last to first)
            self.complete_polygon_area()

    def on_canvas_drag(self, event):
        if self.measurement_mode == "area":
            x = self.canvas_manager.canvas.canvasx(event.x)
            y = self.canvas_manager.canvas.canvasy(event.y)
            self.pen_points.append((x, y))
            
            # Draw temporary smoothed path
            if len(self.pen_points) >= 2:
                if self.pen_line_id:
                    self.canvas_manager.canvas.delete(self.pen_line_id)
                self.pen_line_id = self.canvas_manager.canvas.create_line(
                    self.pen_points, fill=self.area_color, width=2, smooth=True
                )
            return

        if self.canvas_manager.current_line:
            x = self.canvas_manager.canvas.canvasx(event.x)
            y = self.canvas_manager.canvas.canvasy(event.y)
            
            self.canvas_manager.canvas.coords(
                self.canvas_manager.current_line, 
                self.canvas_manager.start_x, self.canvas_manager.start_y, x, y
            )
            
            length_pixels = math.sqrt((x - self.canvas_manager.start_x)**2 + (y - self.canvas_manager.start_y)**2)
            length_units = length_pixels / self.measurement_manager.scale_factor if self.measurement_manager.scale_factor > 0 else length_pixels
            
            if self.measurement_mode == "calibrate":
                # Update current measurement display
                pass
            else:
                # Update current measurement display
                pass

    def on_canvas_release(self, event):
        if self.measurement_mode == "area":
            if len(self.pen_points) < 3:
                messagebox.showwarning("Invalid Input", "Please draw a shape with at least 3 points.")
                self.cleanup_pen_drawing()
                return
    
            # Close the shape (connect last to first)
            closed_points = self.pen_points + [self.pen_points[0]]
    
            # Compute area using shoelace formula or OpenCV
            area_px = self.compute_polygon_area(closed_points)
    
            if area_px <= 0:
                messagebox.showwarning("Invalid Area", "Could not compute valid area.")
                self.cleanup_pen_drawing()
                return
    
            # Determine measurement type context
            current_type = self.measurement_type.get()
            scale = self.measurement_manager.scale_factor
            area_units = area_px / (scale ** 2) if scale > 0 else area_px
    
            if current_type == "area_only":
                # Create new row with area only
                self.add_area_only_measurement(area_px, area_units)
            elif current_type == "area_with_two":
                # Try to update latest row that has length+width but no area
                updated = self.update_latest_complete_measurement_with_area(area_px, area_units)
                if not updated:
                    messagebox.showinfo("Info", "Complete a Length + Width measurement first.")
            
            # Draw final filled polygon (optional)
            self.canvas_manager.canvas.create_polygon(
                self.pen_points, outline=self.area_color, fill='', width=2, smooth=True
            )
            
            self.cleanup_pen_drawing()
            return
    
        if self.canvas_manager.current_line:
            end_x = self.canvas_manager.canvas.canvasx(event.x)
            end_y = self.canvas_manager.canvas.canvasy(event.y)
            
            length_pixels = math.sqrt((end_x - self.canvas_manager.start_x)**2 + (end_y - self.canvas_manager.start_y)**2)
            
            if self.measurement_mode == "calibrate":
                self.calibration_length_px = length_pixels
                self.prompt_calibration_distance()
                
            elif self.measurement_mode == "length":
                self.measurement_manager.pending_length_measurement = {
                    'start_x': self.canvas_manager.start_x, 'start_y': self.canvas_manager.start_y,
                    'end_x': end_x, 'end_y': end_y,
                    'length_pixels': length_pixels
                }
                
                # Get the ID that will be assigned to this measurement
                pending_id = self.measurement_manager.measurement_id
                
                # Draw permanent line with ID as label
                line_id, label_id = self.canvas_manager.draw_measurement_line(
                    self.canvas_manager.start_x, self.canvas_manager.start_y,
                    end_x, end_y, self.dim1_color, 2,
                    "1" if self.display_options_frame.show_labels.get() else "",
                    pending_id
                )
                # Store in pending measurement
                self.measurement_manager.pending_length_measurement.update({
                    'canvas_line_id': line_id,
                    'canvas_label_id': label_id
                })
                
                # Add to table
                self.add_length_to_table()
                
            elif self.measurement_mode == "width":
                self.measurement_manager.pending_width_measurement = {
                    'start_x': self.canvas_manager.start_x, 'start_y': self.canvas_manager.start_y,
                    'end_x': end_x, 'end_y': end_y,
                    'length_pixels': length_pixels
                }
                
                # Find the latest incomplete measurement to get its ID
                latest_measurement = self.measurement_manager.get_latest_incomplete_measurement()
                width_id = latest_measurement['id'] if latest_measurement else self.measurement_manager.measurement_id
                
                # Draw permanent line with ID as label
                line_id, label_id = self.canvas_manager.draw_measurement_line(
                    self.canvas_manager.start_x, self.canvas_manager.start_y,
                    end_x, end_y, self.dim2_color, 2,
                    "W" if self.display_options_frame.show_labels.get() else "",
                    width_id
                )
                self.measurement_manager.pending_width_measurement.update({
                    'canvas_line_id': line_id,
                    'canvas_label_id': label_id
                })
                
                # Add to table
                self.add_width_to_table()
            
            # Remove temporary line
            self.canvas_manager.canvas.delete(self.canvas_manager.current_line)
            self.canvas_manager.current_line = None
            self.measurement_mode = None
            self.canvas_manager.canvas.config(cursor="")
            
            # If we just completed a width measurement and auto-detect is enabled
            if (self.measurement_mode == "width" and 
                self.auto_detect_var.get() and 
                self.measurement_manager.pending_width_measurement):
                
                # Find the latest complete measurement
                latest_measurement = self.measurement_manager.get_latest_incomplete_measurement()
                if latest_measurement and latest_measurement['width_px'] is not None:
                    # Small delay to ensure table is updated
                    self.after(100, lambda: self.run_particle_detection(latest_measurement))
                    
    def complete_polygon_area(self):
        # Compute area
        area_px = self.compute_polygon_area(self.polygon_points)
        if area_px <= 0:
            messagebox.showerror("Invalid Area", "Could not compute valid area.")
            self.cleanup_polygon()
            return
    
        # Get units
        scale = self.measurement_manager.scale_factor
        area_units = area_px / (scale ** 2) if scale > 0 else area_px
    
        # Save based on mode
        current_type = self.measurement_type.get()
        if current_type == "area_only":
            self.add_area_only_measurement(area_px, area_units)
        elif current_type == "area_with_two":
            updated = self.update_latest_complete_measurement_with_area(area_px, area_units)
            if not updated:
                messagebox.showinfo("Info", "Complete a Length + Width measurement first.")
    
        # Draw final polygon
        self.polygon_final_id = self.canvas_manager.canvas.create_polygon(
            self.polygon_points, outline=self.area_color, fill='', width=2
        )
    
        self.cleanup_polygon(temp_only=True)  # Keep final polygon

    def compute_polygon_area(self, points):
        """Shoelace formula"""
        n = len(points)
        if n < 3:
            return 0.0
        area = 0.0
        for i in range(n):
            j = (i + 1) % n
            area += points[i][0] * points[j][1]
            area -= points[j][0] * points[i][1]
        return abs(area) / 2.0
    
    def cleanup_polygon(self, temp_only=False):
        # Delete temporary lines/points
        for item_id in self.polygon_line_ids:
            self.canvas_manager.canvas.delete(item_id)
        self.polygon_line_ids = []
        self.polygon_points = []
        if not temp_only and self.polygon_final_id:
            self.canvas_manager.canvas.delete(self.polygon_final_id)
            self.polygon_final_id = None
        self.measurement_mode = None
        self.canvas_manager.canvas.config(cursor="")
        
    def cleanup_pen_drawing(self):
        if self.pen_line_id:
            self.canvas_manager.canvas.delete(self.pen_line_id)
            self.pen_line_id = None
        self.pen_points = []
        self.measurement_mode = None
        self.canvas_manager.canvas.config(cursor="")
        
    def add_area_only_measurement(self, area_px, area_units):
        measurement = {
            'id': self.measurement_manager.measurement_id,
            'l_start_x': None, 'l_start_y': None, 'l_end_x': None, 'l_end_y': None,
            'length_px': None, 'length_units': None,
            'w_start_x': None, 'w_start_y': None, 'w_end_x': None, 'w_end_y': None,
            'width_px': None, 'width_units': None,
            'area_px': area_px,
            'area_units': area_units
        }
        self.measurement_manager.measurements.append(measurement)
        self.measurement_manager.measurement_id += 1
    
        # Insert into table
        self.data_table.insert("", tk.END, values=(
            measurement['id'],
            "", "", "", "", "", "",
            "", "", "", "", "", "",
            f"{area_px:.2f}", f"{area_units:.2f}",
            "", "", "", "", ""  # auto-detection cols
        ))
        self.update_statistics()
        
    def update_latest_complete_measurement_with_area(self, area_px, area_units):
        # Find latest measurement with both length and width, but no area
        for measurement in reversed(self.measurement_manager.measurements):
            if (measurement.get('length_px') is not None and 
                measurement.get('width_px') is not None and
                measurement.get('area_px') is None):
                measurement['area_px'] = area_px
                measurement['area_units'] = area_units
                self.update_measurement_in_table(measurement['id'])
                return True
        return False

    def on_canvas_motion(self, event):
        x = self.canvas_manager.canvas.canvasx(event.x)
        y = self.canvas_manager.canvas.canvasy(event.y)
        self.master.master.title(f"Image Measurement Tool - Coordinates: ({x:.1f}, {y:.1f})")

    def on_mouse_wheel(self, event):
        if event.delta > 0:
            self.zoom_image(1.1)
        else:
            self.zoom_image(0.9)

    # Data table methods
    def add_length_to_table(self):
        if not self.measurement_manager.pending_length_measurement:
            return
            
        measurement = self.measurement_manager.add_measurement(
            self.measurement_manager.pending_length_measurement, "length"
        )
        
        if measurement:
            # Insert new row
            self.data_table.insert("", tk.END, values=(
                measurement['id'],
                f"{measurement['l_start_x']:.1f}",
                f"{measurement['l_start_y']:.1f}",
                f"{measurement['l_end_x']:.1f}",
                f"{measurement['l_end_y']:.1f}",
                f"{measurement['length_px']:.2f}",
                f"{measurement['length_units']:.2f}",
                "", "", "", "", "", "", "", "", "", "", ""  # Empty width and auto-detection columns
            ))
            
            self.measurement_manager.pending_length_measurement = None
            self.update_statistics()
            self.update_measurement_buttons()

    def add_width_to_table(self):
        if not self.measurement_manager.pending_width_measurement:
            return
            
        measurement = self.measurement_manager.add_measurement(
            self.measurement_manager.pending_width_measurement, "width"
        )
        
        if measurement:
            # Find and update the existing row
            for item in self.data_table.get_children():
                values = self.data_table.item(item)['values']
                if values[0] == measurement['id']:  # Match by ID
                    # Update the row with width data
                    self.data_table.item(item, values=(
                        measurement['id'],
                        f"{measurement['l_start_x']:.1f}",
                        f"{measurement['l_start_y']:.1f}",
                        f"{measurement['l_end_x']:.1f}",
                        f"{measurement['l_end_y']:.1f}",
                        f"{measurement['length_px']:.2f}",
                        f"{measurement['length_units']:.2f}",
                        f"{measurement['w_start_x']:.1f}",
                        f"{measurement['w_start_y']:.1f}",
                        f"{measurement['w_end_x']:.1f}",
                        f"{measurement['w_end_y']:.1f}",
                        f"{measurement['width_px']:.2f}",
                        f"{measurement['width_units']:.2f}",
                        "", "", "", "", "", ""  # Empty auto-detection columns
                    ))
                    break
            
            self.measurement_manager.pending_width_measurement = None
            self.update_statistics()
            self.update_measurement_buttons()

    # Other controller methods
    def update_colors(self, event=None):
        self.dim1_color = self.display_options_frame.dim1_color_var.get()
        self.dim2_color = self.display_options_frame.dim2_color_var.get()
        self.dim3_color = self.display_options_frame.dim3_color_var.get()
        self.dim4_color = self.display_options_frame.dim4_color_var.get()
        self.area_color = self.display_options_frame.area_color_var.get()

    def toggle_column_visibility(self, column_name):
        # Get current visibility state
        is_visible = self.table_display_frame.column_vars[column_name].get()
        
        # Build list of currently visible columns (from ALL tracked columns)
        visible_cols = [
            col for col, var in self.table_display_frame.column_vars.items()
            if var.get()
        ]
        
        # Ensure at least one column remains visible
        if not visible_cols:
            self.table_display_frame.column_vars[column_name].set(True)
            visible_cols = [column_name]
        
        # Apply to Treeview
        self.data_table.configure(displaycolumns=visible_cols)

    def increase_table_width(self):
        current_width = int(self.table_width_var.get())
        new_width = current_width + 50
        self.table_width_var.set(str(new_width))
        self.apply_table_width()

    def decrease_table_width(self):
        current_width = int(self.table_width_var.get())
        new_width = max(400, current_width - 50)
        self.table_width_var.set(str(new_width))
        self.apply_table_width()

    def apply_table_width(self):
        try:
            new_width = int(self.table_width_var.get())
            self.display_panel.configure(width=new_width)
            self.update()
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number for table width")

    def prompt_calibration_distance(self):
        dialog = tk.Toplevel(self)
        dialog.title("Calibration")
        dialog.geometry("300x150")
        dialog.transient(self)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Enter known distance:").pack(pady=10)
        
        distance_var = tk.StringVar()
        distance_entry = ttk.Entry(dialog, textvariable=distance_var)
        distance_entry.pack(pady=5)
        
        ttk.Label(dialog, text="Units:").pack()
        unit_var = tk.StringVar(value="mm")
        unit_combo = ttk.Combobox(dialog, textvariable=unit_var,
                                 values=["mm", "cm", "inches"])
        unit_combo.pack(pady=5)
        
        def apply_calibration():
            try:
                distance = float(distance_var.get())
                if distance > 0:
                    self.measurement_manager.scale_factor = self.calibration_length_px / distance
                    self.measurement_manager.unit = unit_var.get()
                    self.scale_var.set(str(self.measurement_manager.scale_factor))
                    self.unit_var.set(self.measurement_manager.unit)
                    self.scale_display.config(text=f"Current: {self.measurement_manager.scale_factor:.2f} px/{self.measurement_manager.unit}")
                    dialog.destroy()
                    messagebox.showinfo("Success", "Calibration applied successfully!")
                else:
                    messagebox.showerror("Error", "Distance must be positive")
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid number")
        
        ttk.Button(dialog, text="Apply", command=apply_calibration).pack(pady=10)
        distance_entry.focus()

    def apply_scale(self):
        try:
            self.measurement_manager.scale_factor = float(self.scale_var.get())
            self.measurement_manager.unit = self.unit_var.get()
            self.scale_display.config(text=f"Current: {self.measurement_manager.scale_factor:.2f} px/{self.measurement_manager.unit}")
            self.update_measurements_display()
            messagebox.showinfo("Success", "Scale factor applied!")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid scale factor")

    def delete_selected_measurement(self):
        selected = self.data_table.selection()
        if not selected:
            return
    
        ids_to_delete = []
        for item in selected:
            values = self.data_table.item(item)['values']
            measurement_id = values[0]
            ids_to_delete.append(measurement_id)
    
        # Delete from canvas FIRST
        for measurement in self.measurement_manager.measurements[:]:
            if measurement['id'] in ids_to_delete:
                # Delete length line/label
                if measurement.get('canvas_line_id'):
                    self.canvas_manager.canvas.delete(measurement['canvas_line_id'])
                if measurement.get('canvas_label_id'):
                    self.canvas_manager.canvas.delete(measurement['canvas_label_id'])
                # Delete width line/label
                if measurement.get('canvas_line_id_width'):
                    self.canvas_manager.canvas.delete(measurement['canvas_line_id_width'])
                if measurement.get('canvas_label_id_width'):
                    self.canvas_manager.canvas.delete(measurement['canvas_label_id_width'])
                # Delete any contours (if present)
                # (You may need to store contour IDs in the measurement too)
    
        # Then remove from data structures
        self.measurement_manager.measurements = [
            m for m in self.measurement_manager.measurements 
            if m['id'] not in ids_to_delete
        ]
        for item in selected:
            self.data_table.delete(item)
    
        self.rearrange_measurement_ids()  # This will redraw with new IDs
        self.update_statistics()
        self.update_measurement_buttons()
    
    def rearrange_measurement_ids(self):
        """Rearrange measurement IDs to be sequential after deletion and update line labels"""
        # Sort measurements by their current ID to maintain order
        self.measurement_manager.measurements.sort(key=lambda x: x['id'])
        
        # Clear all measurements from canvas first
        self.canvas_manager.clear_measurements()
        
        # Reassign sequential IDs starting from 1 and redraw measurements
        for new_id, measurement in enumerate(self.measurement_manager.measurements, 1):
            measurement['id'] = new_id
            
            # Redraw length measurement with new ID
            if measurement['l_start_x'] is not None:
                self.canvas_manager.draw_measurement_line(
                    measurement['l_start_x'], measurement['l_start_y'],
                    measurement['l_end_x'], measurement['l_end_y'],
                    self.dim1_color, 2, "", new_id
                )
            
            # Redraw width measurement with new ID
            if measurement['w_start_x'] is not None:
                self.canvas_manager.draw_measurement_line(
                    measurement['w_start_x'], measurement['w_start_y'],
                    measurement['w_end_x'], measurement['w_end_y'],
                    self.dim2_color, 2, "", new_id
                )
        
        # Update the measurement_id counter for new measurements
        self.measurement_manager.measurement_id = len(self.measurement_manager.measurements) + 1
        
        # Refresh the entire table with new IDs
        self.refresh_measurement_table()
    
    def refresh_measurement_table(self):
        """Refresh the entire measurement table with updated IDs and redraw measurements"""
        # Clear the canvas measurements first
        self.canvas_manager.clear_measurements()
        
        # Clear the table
        self.data_table.delete(*self.data_table.get_children())
        
        # Re-populate with updated measurements and redraw lines
        for measurement in self.measurement_manager.measurements:
            # Draw length measurement with updated ID
            if measurement['l_start_x'] is not None:
                self.canvas_manager.draw_measurement_line(
                    measurement['l_start_x'], measurement['l_start_y'],
                    measurement['l_end_x'], measurement['l_end_y'], 
                    self.dim1_color, 2, "", measurement['id']
                )
            
            # Draw width measurement with updated ID
            if measurement['w_start_x'] is not None:
                self.canvas_manager.draw_measurement_line(
                    measurement['w_start_x'], measurement['w_start_y'],
                    measurement['w_end_x'], measurement['w_end_y'],
                    self.dim2_color, 2, "", measurement['id']
                )
            
            # Calculate unit values if scale factor is set
            scale = self.measurement_manager.scale_factor
            unit = self.measurement_manager.unit
            
            length_units = measurement['length_px'] / scale if scale > 0 else measurement['length_px']
            width_units = measurement['width_px'] / scale if scale > 0 and measurement['width_px'] else 0
            
            auto_area_units = (measurement.get('auto_area_px', 0) / (scale ** 2) 
                              if scale > 0 and measurement.get('auto_area_px') else 0)
            
            base_values = [
                measurement['id'],  # This now has the rearranged ID
                f"{measurement['l_start_x']:.1f}", f"{measurement['l_start_y']:.1f}",
                f"{measurement['l_end_x']:.1f}", f"{measurement['l_end_y']:.1f}",
                f"{measurement['length_px']:.2f}", f"{length_units:.2f}",
                f"{measurement.get('w_start_x', ''):.1f}" if measurement.get('w_start_x') else "",
                f"{measurement.get('w_start_y', ''):.1f}" if measurement.get('w_start_y') else "",
                f"{measurement.get('w_end_x', ''):.1f}" if measurement.get('w_end_x') else "",
                f"{measurement.get('w_end_y', ''):.1f}" if measurement.get('w_end_y') else "",
                f"{measurement.get('width_px', ''):.2f}" if measurement.get('width_px') else "",
                f"{width_units:.2f}" if measurement.get('width_px') else "",
            ]
            
            # Auto-detection values
            auto_values = [
                f"{measurement.get('auto_area_px', ''):.1f}" if measurement.get('auto_area_px') else "",
                f"{auto_area_units:.2f}" if measurement.get('auto_area_px') else "",
                f"{measurement.get('major_axis', ''):.1f}" if measurement.get('major_axis') else "",
                f"{measurement.get('minor_axis', ''):.1f}" if measurement.get('minor_axis') else "",
                f"{measurement.get('detection_confidence', ''):.1%}" if measurement.get('detection_confidence') else "",
                measurement.get('detection_method', '') or ""
            ]
            
            # Insert row with updated values
            self.data_table.insert("", tk.END, values=base_values + auto_values)

    def clear_measurements(self):
        self.canvas_manager.clear_measurements()  # This already deletes all lines & contours
        self.measurement_manager.clear_measurements()
        self.data_table.delete(*self.data_table.get_children())
        self.update_statistics()
        self.update_measurement_buttons()
        
    def update_statistics(self):
        stats = self.measurement_manager.get_statistics()
        
        self.l_count.config(text=f"L. Count: {stats['l_count']}")
        self.w_count.config(text=f"W. Count: {stats['w_count']}")
        
        if stats['l_count'] > 0:
            self.l_min.config(text=f"L. Min: {stats['l_min']:.2f}")
            self.l_max.config(text=f"L. Max: {stats['l_max']:.2f}")
            self.l_avg.config(text=f"L. Avg: {stats['l_avg']:.2f}")
        else:
            self.l_min.config(text="L. Min: --")
            self.l_max.config(text="L. Max: --")
            self.l_avg.config(text="L. Avg: --")
            
        if stats['w_count'] > 0:
            self.w_min.config(text=f"W. Min: {stats['w_min']:.2f}")
            self.w_max.config(text=f"W. Max: {stats['w_max']:.2f}")
            self.w_avg.config(text=f"W. Avg: {stats['w_avg']:.2f}")
        else:
            self.w_min.config(text="W. Min: --")
            self.w_max.config(text="W. Max: --")
            self.w_avg.config(text="W. Avg: --")

    def update_measurements_display(self):
        # Update all measurements in table with new scale
        for item in self.data_table.get_children():
            values = self.data_table.item(item)['values']
            # Find corresponding measurement
            measurement_id = values[0]
            for measurement in self.measurement_manager.measurements:
                if measurement['id'] == measurement_id:
                    # Update length units
                    if measurement['length_px'] is not None:
                        new_length_units = measurement['length_px'] / self.measurement_manager.scale_factor if self.measurement_manager.scale_factor > 0 else measurement['length_px']
                        values[6] = f"{new_length_units:.2f}"
                    
                    # Update width units  
                    if measurement['width_px'] is not None:
                        new_width_units = measurement['width_px'] / self.measurement_manager.scale_factor if self.measurement_manager.scale_factor > 0 else measurement['width_px']
                        values[12] = f"{new_width_units:.2f}"
                    
                    self.data_table.item(item, values=values)
                    break
        
        self.update_statistics()

    def export_data(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if filename:
            try:
                data = []
                for item in self.data_table.get_children():
                    values = self.data_table.item(item)['values']
                    data.append({
                        'ID': values[0],
                        'L_start_X': values[1], 'L_start_Y': values[2],
                        'L_End_X': values[3], 'L_End_Y': values[4],
                        'Length_px': values[5], f'Length_{self.measurement_manager.unit}': values[6],
                        'W_start_X': values[7], 'W_start_Y': values[8],
                        'W_End_X': values[9], 'W_End_Y': values[10],
                        'Width_px': values[11], f'Width_{self.measurement_manager.unit}': values[12],
                        # NEW: Auto-detection columns
                        'Auto_Area_px': values[13],
                        f'Auto_Area_{self.measurement_manager.unit}': values[14],
                        'Major_Axis_px': values[15],
                        'Minor_Axis_px': values[16],
                        'Detection_Confidence': values[17],
                        'Detection_Method': values[18]
                    })
                
                df = pd.DataFrame(data)
                df.to_csv(filename, index=False)
                messagebox.showinfo("Success", f"Data exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not export data:\n{str(e)}")

    def save_annotated_image(self):
        """Save annotated image without file dialog - ACTUALLY SAVES NOW"""
        if not self.canvas_manager.original_filename:
            messagebox.showinfo("Info", "No image loaded to save")
            return
        
        try:
            # Auto-generate filename
            base_name = os.path.splitext(self.canvas_manager.original_filename)[0]
            save_path = f"{base_name}_annotated.png"
            
            # Create a copy of the original image
            annotated_image = self.canvas_manager.original_image.copy()
            draw = ImageDraw.Draw(annotated_image)
            
            # Draw measurements on the image
            for measurement in self.measurement_manager.measurements:
                # Convert canvas coordinates to image coordinates
                scale_x = self.canvas_manager.original_image.width / (self.canvas_manager.original_image.width * self.canvas_manager.zoom_level)
                scale_y = self.canvas_manager.original_image.height / (self.canvas_manager.original_image.height * self.canvas_manager.zoom_level)
                
                # Draw length measurement
                if measurement['l_start_x'] is not None:
                    start_x = measurement['l_start_x'] * scale_x
                    start_y = measurement['l_start_y'] * scale_y
                    end_x = measurement['l_end_x'] * scale_x
                    end_y = measurement['l_end_y'] * scale_y
                    
                    draw.line([(start_x, start_y), (end_x, end_y)], fill=self.dim1_color, width=3)
                
                # Draw width measurement
                if measurement['w_start_x'] is not None:
                    start_x = measurement['w_start_x'] * scale_x
                    start_y = measurement['w_start_y'] * scale_y
                    end_x = measurement['w_end_x'] * scale_x
                    end_y = measurement['w_end_y'] * scale_y
                    
                    draw.line([(start_x, start_y), (end_x, end_y)], fill=self.dim2_color, width=3)
            
            # Save the image
            annotated_image.save(save_path)
            messagebox.showinfo("Success", f"Annotated image saved as:\n{save_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not save annotated image: {str(e)}")

class MainTab(ttk.Frame):
    """Main tab - currently empty"""
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.setup_tab()
    
    def setup_tab(self):
        # Welcome message and main application content
        welcome_frame = ttk.Frame(self)
        welcome_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=100)
        
        title_label = tk.Label(welcome_frame, text="📐 Image Measurement Tool Suite", 
                              font=('Segoe UI', 24, 'bold'))
        title_label.pack(pady=20)
        
        description_label = tk.Label(welcome_frame, 
                                   text="Professional Image Analysis and Measurement Application\n\n"
                                        "Switch to the 'Image Measurement' tab to start measuring images.",
                                   font=('Segoe UI', 12), justify=tk.CENTER)
        description_label.pack(pady=10)
        
        features_label = tk.Label(welcome_frame,
                                text="• Precise distance measurements\n"
                                     "• Multiple measurement types\n"
                                     "• Calibration for real-world units\n"
                                     "• Export data to CSV\n"
                                     "• Save annotated images",
                                font=('Segoe UI', 10), justify=tk.LEFT)
        features_label.pack(pady=20)


class ModernImageMeasurementTool:
    """Main application controller with tabs"""
    def __init__(self, root):
        self.root = root
        self.root.title("Image Measurement Tool Suite - Professional")
        self.root.geometry("1400x900")
        self.root.minsize(1200, 800)
        
        # Configure modern styling
        self.configure_modern_styles()
        
        # Setup UI with tabs
        self.setup_tabbed_interface()
        
    def configure_modern_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
    def setup_tabbed_interface(self):
        # Create notebook (tab container)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create tabs
        self.main_tab = MainTab(self.notebook, self)
        self.image_measurement_tab = ImageMeasurementTab(self.notebook, self)
        
        # Add tabs to notebook
        self.notebook.add(self.main_tab, text="Main")
        self.notebook.add(self.image_measurement_tab, text="Image Measurement")
        
        # Set default tab
        self.notebook.select(1)  # Select Image Measurement tab by default


if __name__ == "__main__":
    root = tk.Tk()
    app = ModernImageMeasurementTool(root)
    root.mainloop()
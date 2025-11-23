"""
Smart Classroom Student Monitoring System - GUI Application
Main application with graphical interface for easy management
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import subprocess
import threading
import os
import sys
from pathlib import Path
import webbrowser

class ClassroomMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Hệ thống Giám sát Lớp học Thông minh")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # Get the project directory
        self.project_dir = Path(__file__).parent
        self.python_path = self.project_dir / ".venv" / "Scripts" / "python.exe"
        
        # Process tracking
        self.current_process = None
        self.is_running = False
        
        # Camera source configuration
        self.camera_source = tk.StringVar(value="webcam")
        self.ip_cam_url = tk.StringVar(value="http://192.168.1.14:8080/video")
        
        # Configure style
        self.setup_style()
        
        # Create UI
        self.create_header()
        self.create_camera_section()
        self.create_module_section()
        self.create_log_section()
        self.create_control_section()
        self.create_status_bar()
        
        # Check setup
        self.check_setup()
    
    def setup_style(self):
        """Configure the application style"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Colors
        self.bg_color = "#f0f0f0"
        self.primary_color = "#2196F3"
        self.success_color = "#4CAF50"
        self.danger_color = "#f44336"
        self.warning_color = "#ff9800"
        
        self.root.configure(bg=self.bg_color)
        
        # Configure styles
        style.configure('Header.TLabel', 
                       font=('Arial', 18, 'bold'),
                       background=self.bg_color,
                       foreground=self.primary_color)
        
        style.configure('Module.TButton',
                       font=('Arial', 11),
                       padding=10)
        
        style.configure('Control.TButton',
                       font=('Arial', 10, 'bold'),
                       padding=8)
    
    def create_header(self):
        """Create application header"""
        header_frame = tk.Frame(self.root, bg=self.primary_color, height=90)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Main title
        title_label = tk.Label(header_frame, 
                              text="🎓 Hệ thống Giám sát Lớp học Thông minh",
                              font=('Arial', 22, 'bold'),
                              bg=self.primary_color,
                              fg='white')
        title_label.pack(pady=15)
        
        # Subtitle
        subtitle_label = tk.Label(header_frame,
                                 text="Smart Classroom Monitoring System",
                                 font=('Arial', 10),
                                 bg=self.primary_color,
                                 fg='#E3F2FD')
        subtitle_label.pack()
    
    def create_camera_section(self):
        """Create camera source selection section"""
        camera_frame = ttk.LabelFrame(self.root, text="  ⚙️ Camera  ", padding=8)
        camera_frame.pack(fill=tk.X, padx=20, pady=(15, 5))
        
        # Main horizontal layout
        main_container = tk.Frame(camera_frame, bg='white')
        main_container.pack(fill=tk.X)
        
        # Left side - Radio buttons (compact)
        radio_frame = tk.Frame(main_container, bg='white')
        radio_frame.pack(side=tk.LEFT, padx=(0, 15))
        
        # Webcam option
        webcam_radio = tk.Radiobutton(radio_frame,
                                     text="📹 Webcam",
                                     variable=self.camera_source,
                                     value="webcam",
                                     font=('Arial', 9),
                                     bg='white',
                                     activebackground='white',
                                     cursor='hand2',
                                     command=self.on_camera_change)
        webcam_radio.pack(side=tk.LEFT, padx=(0, 10))
        
        # IP Camera option
        ipcam_radio = tk.Radiobutton(radio_frame,
                                    text="📱 IP Cam",
                                    variable=self.camera_source,
                                    value="ipcam",
                                    font=('Arial', 9),
                                    bg='white',
                                    activebackground='white',
                                    cursor='hand2',
                                    command=self.on_camera_change)
        ipcam_radio.pack(side=tk.LEFT)
        
        # Right side - URL input and button
        input_frame = tk.Frame(main_container, bg='white')
        input_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.url_entry = tk.Entry(input_frame,
                                 textvariable=self.ip_cam_url,
                                 font=('Arial', 9),
                                 state='disabled')
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        # Test button (compact)
        test_btn = tk.Button(input_frame,
                           text="Test",
                           command=self.test_camera,
                           font=('Arial', 8),
                           bg='#757575', fg='white',
                           relief=tk.FLAT,
                           cursor='hand2',
                           borderwidth=0,
                           padx=8, pady=3,
                           activebackground='#616161',
                           activeforeground='white')
        test_btn.pack(side=tk.LEFT)
        
        # Status label (smaller)
        self.camera_status_label = tk.Label(camera_frame,
                                           text="✓ Webcam",
                                           font=('Arial', 8),
                                           bg='white',
                                           fg=self.success_color)
        self.camera_status_label.pack(anchor=tk.W, pady=(5, 0))
    
    def on_camera_change(self):
        """Handle camera source change"""
        if self.camera_source.get() == "ipcam":
            self.url_entry.config(state='normal')
            self.camera_status_label.config(
                text=f"✓ IP Cam: {self.ip_cam_url.get()}",
                fg=self.primary_color
            )
        else:
            self.url_entry.config(state='disabled')
            self.camera_status_label.config(
                text="✓ Webcam",
                fg=self.success_color
            )
        self.log(f"[CONFIG] Đã chuyển nguồn camera: {self.get_camera_display_name()}")
    
    def get_camera_display_name(self):
        """Get camera source display name"""
        if self.camera_source.get() == "ipcam":
            return f"IP Camera ({self.ip_cam_url.get()})"
        return "Webcam"
    
    def test_camera(self):
        """Test camera connection"""
        import cv2
        import time
        
        try:
            source = self.ip_cam_url.get() if self.camera_source.get() == "ipcam" else 0
            self.log(f"\n[TEST] Đang kiểm tra kết nối camera: {self.get_camera_display_name()}...")
            
            # Set timeout for IP camera
            cap = cv2.VideoCapture(source)
            if self.camera_source.get() == "ipcam":
                cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000)  # 5 seconds timeout
                cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, 5000)
            
            if cap.isOpened():
                self.log("[*] Camera opened, đang thử đọc khung hình...")
                time.sleep(0.5)  # Wait a bit for camera to initialize
                
                ret, frame = cap.read()
                cap.release()
                
                if ret and frame is not None:
                    self.log("[OK] Kết nối camera thành công!", "success")
                    messagebox.showinfo("Thành công", 
                                      f"Kết nối {self.get_camera_display_name()} thành công!\n\n"
                                      f"Độ phân giải: {frame.shape[1]}x{frame.shape[0]}")
                else:
                    self.log("[ERROR] Không thể đọc khung hình từ camera", "error")
                    if self.camera_source.get() == "ipcam":
                        messagebox.showerror("Lỗi", 
                                           "Không thể đọc dữ liệu từ IP Camera\n\n"
                                           "Gợi ý:\n"
                                           "- Thử: http://IP:PORT/video\n"
                                           "- Hoặc: http://IP:PORT/videostream.cgi\n"
                                           "- Hoặc: http://IP:PORT (không có /video)\n\n"
                                           "Ví dụ: http://192.168.1.14:8080/video")
                    else:
                        messagebox.showerror("Lỗi", "Không thể đọc dữ liệu từ webcam")
            else:
                self.log(f"[ERROR] Không thể kết nối đến camera", "error")
                
                if self.camera_source.get() == "ipcam":
                    url = self.ip_cam_url.get()
                    suggestions = "Gợi ý kiểm tra:\n\n"
                    suggestions += "1. URL đúng định dạng:\n"
                    suggestions += "   - http://192.168.1.14:8080/video\n"
                    suggestions += "   - http://192.168.1.14:8080/videostream.cgi\n"
                    suggestions += "   - http://IP:PORT (không dùng https://)\n\n"
                    suggestions += "2. Kiểm tra IP Camera app (DroidCam, IP Webcam)\n"
                    suggestions += "3. Cùng mạng Wi-Fi với máy tính\n"
                    suggestions += "4. Tắt firewall tạm thời để test\n\n"
                    
                    if "https://" in url:
                        suggestions += "⚠️ Lưu ý: Nên dùng http:// thay vì https://"
                    
                    messagebox.showerror("Lỗi kết nối", 
                                       f"Không thể kết nối đến IP Camera\n"
                                       f"URL hiện tại: {url}\n\n{suggestions}")
                else:
                    messagebox.showerror("Lỗi", 
                                       "Không thể kết nối đến Webcam\n\n"
                                       "Vui lòng kiểm tra:\n"
                                       "- Webcam đã kích hoạt\n"
                                       "- Không ứng dụng nào khác đang dùng webcam\n"
                                       "- Driver webcam đã cài đặt")
        except Exception as e:
            self.log(f"[ERROR] Lỗi kiểm tra camera: {str(e)}", "error")
            error_msg = str(e)
            if "timeout" in error_msg.lower():
                messagebox.showerror("Lỗi Timeout", 
                                   f"Kết nối camera quá thời gian\n\n"
                                   f"Kiểm tra lại URL và kết nối mạng")
            else:
                messagebox.showerror("Lỗi", f"Lỗi kiểm tra camera:\n{error_msg}")
    
    def create_module_section(self):
        """Create module selection section"""
        module_frame = ttk.LabelFrame(self.root, text="  Các Mô-đun Giám sát  ", padding=15)
        module_frame.pack(fill=tk.BOTH, expand=False, padx=20, pady=15)
        
        # Module descriptions
        modules = [
            {
                'name': 'Phát hiện Giơ tay',
                'file': 'HandRaiseDetection.py',
                'desc': 'Phát hiện khi học sinh giơ tay\nGhi vào: attendance.xlsx',
                'icon': '✋',
                'excel': 'attendance.xlsx'
            },
            {
                'name': 'Tư thế Đầu & Chú ý',
                'file': 'headposition.py',
                'desc': 'Theo dõi mức độ chú ý của học sinh\nGhi vào: attention.xlsx',
                'icon': '👀',
                'excel': 'attention.xlsx'
            },
            {
                'name': 'Nhận diện Cảm xúc',
                'file': 'emotion.py',
                'desc': 'Nhận diện cảm xúc khuôn mặt học sinh\nGhi vào: emotion_attendance.xlsx',
                'icon': '😊',
                'excel': 'emotion_attendance.xlsx'
            },
            {
                'name': 'Phân tích Ngôn ngữ Cơ thể',
                'file': 'BodyLanguageAnalysis.py',
                'desc': 'Phân tích tư thế và sự tương tác\nGhi vào: student_attendance.xlsx',
                'icon': '🧍',
                'excel': 'student_attendance.xlsx'
            }
        ]
        
        # Create grid of module buttons
        for i, module in enumerate(modules):
            row = i // 2
            col = i % 2
            
            # Module card frame with shadow effect
            card_frame = tk.Frame(module_frame, relief=tk.FLAT, 
                                 borderwidth=0, bg='white',
                                 highlightbackground='#e0e0e0',
                                 highlightthickness=1)
            card_frame.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
            
            # Icon and title
            title_frame = tk.Frame(card_frame, bg='white')
            title_frame.pack(fill=tk.X, padx=10, pady=5)
            
            icon_label = tk.Label(title_frame, text=module['icon'], 
                                 font=('Arial', 24), bg='white')
            icon_label.pack(side=tk.LEFT, padx=5)
            
            name_label = tk.Label(title_frame, text=module['name'],
                                 font=('Arial', 12, 'bold'),
                                 bg='white', fg=self.primary_color)
            name_label.pack(side=tk.LEFT, padx=5)
            
            # Description
            desc_label = tk.Label(card_frame, text=module['desc'],
                                 font=('Arial', 9),
                                 bg='white', fg='#666',
                                 justify=tk.LEFT)
            desc_label.pack(padx=10, pady=5)
            
            # Buttons frame
            btn_frame = tk.Frame(card_frame, bg='white')
            btn_frame.pack(pady=10, padx=10, fill=tk.X)
            
            # Run button
            run_btn = tk.Button(btn_frame, text="▶ Chạy",
                           command=lambda m=module: self.run_module(m['file']),
                           font=('Arial', 10, 'bold'),
                           bg=self.success_color, fg='white',
                           relief=tk.FLAT,
                           cursor='hand2',
                           borderwidth=0,
                           padx=15, pady=8,
                           activebackground='#43a047',
                           activeforeground='white')
            run_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
            
            # Open Excel button
            excel_btn = tk.Button(btn_frame, text="📊 Xem Excel",
                           command=lambda m=module: self.open_excel(m['excel']),
                           font=('Arial', 9),
                           bg='#00897B', fg='white',
                           relief=tk.FLAT,
                           cursor='hand2',
                           borderwidth=0,
                           padx=10, pady=8,
                           activebackground='#00695C',
                           activeforeground='white')
            excel_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Configure grid weights
        module_frame.columnconfigure(0, weight=1)
        module_frame.columnconfigure(1, weight=1)
    
    def create_log_section(self):
        """Create log output section"""
        log_frame = ttk.LabelFrame(self.root, text="  Kết quả Console  ", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        
        # Log text area
        self.log_text = scrolledtext.ScrolledText(log_frame, 
                                                  height=12,
                                                  font=('Consolas', 9),
                                                  bg='#1e1e1e',
                                                  fg='#d4d4d4',
                                                  insertbackground='white')
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Add welcome message
        self.log("=" * 60)
        self.log("Hệ thống Giám sát Lớp học Thông minh Sẵn sàng")
        self.log("=" * 60)
        self.log("Chọn một mô-đun ở trên để bắt đầu giám sát")
        self.log("")
    
    def create_control_section(self):
        """Create control buttons section"""
        control_frame = tk.Frame(self.root, bg=self.bg_color)
        control_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Left side - action buttons
        left_frame = tk.Frame(control_frame, bg=self.bg_color)
        left_frame.pack(side=tk.LEFT)
        
        self.stop_btn = tk.Button(left_frame, text="⏹ Dừng Mô-đun",
                                  command=self.stop_module,
                                  font=('Arial', 10, 'bold'),
                                  bg=self.danger_color, fg='white',
                                  padx=20, pady=10, 
                                  relief=tk.FLAT,
                                  cursor='hand2',
                                  state=tk.DISABLED,
                                  borderwidth=0,
                                  activebackground='#d32f2f',
                                  activeforeground='white')
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        clear_btn = tk.Button(left_frame, text="🗑 Xóa Nhật ký",
                             command=self.clear_log,
                             font=('Arial', 10),
                             bg='#757575', fg='white',
                             padx=20, pady=10,
                             relief=tk.FLAT,
                             cursor='hand2',
                             borderwidth=0,
                             activebackground='#616161',
                             activeforeground='white')
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        # Right side - utility buttons
        right_frame = tk.Frame(control_frame, bg=self.bg_color)
        right_frame.pack(side=tk.RIGHT)
        
        folder_btn = tk.Button(right_frame, text="📂 Ảnh Học sinh",
                              command=self.open_student_folder,
                              font=('Arial', 10),
                              bg=self.warning_color, fg='white',
                              padx=20, pady=10,
                              relief=tk.FLAT,
                              cursor='hand2',
                              borderwidth=0,
                              activebackground='#f57c00',
                              activeforeground='white')
        folder_btn.pack(side=tk.LEFT, padx=5)
        
        help_btn = tk.Button(right_frame, text="❓ Trợ giúp",
                            command=self.show_help,
                            font=('Arial', 10),
                            bg=self.primary_color, fg='white',
                            padx=20, pady=10,
                            relief=tk.FLAT,
                            cursor='hand2',
                            borderwidth=0,
                            activebackground='#1976D2',
                            activeforeground='white')
        help_btn.pack(side=tk.LEFT, padx=5)
    
    def create_status_bar(self):
        """Create status bar"""
        self.status_frame = tk.Frame(self.root, bg='#e0e0e0', height=30)
        self.status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        self.status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(self.status_frame, 
                                     text="● Sẵn sàng",
                                     font=('Arial', 9),
                                     bg='#e0e0e0', fg=self.success_color,
                                     anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        # System info
        info_text = f"Python {sys.version.split()[0]} | Dự án: {self.project_dir.name}"
        info_label = tk.Label(self.status_frame,
                             text=info_text,
                             font=('Arial', 8),
                             bg='#e0e0e0', fg='#666',
                             anchor=tk.E)
        info_label.pack(side=tk.RIGHT, padx=10)
    
    def check_setup(self):
        """Check if the system is properly set up"""
        warnings = []
        errors = []
        
        # Check Python environment
        if not self.python_path.exists():
            errors.append("Không tìm thấy môi trường ảo")
        
        # Check student images folder
        student_img_folder = self.project_dir / "student image"
        if not student_img_folder.exists():
            errors.append("Không tìm thấy thư mục 'student image'")
        else:
            images = list(student_img_folder.glob("*.jpg")) + \
                    list(student_img_folder.glob("*.png")) + \
                    list(student_img_folder.glob("*.jpeg"))
            if len(images) == 0:
                warnings.append("Không tìm thấy ảnh học sinh - Các mô-đun sẽ thất bại nếu không có ảnh")
        
        # Check model files
        if not (self.project_dir / "emotion_detection_model.h5").exists():
            errors.append("Không tìm thấy emotion_detection_model.h5 - Mô-đun Cảm xúc sẽ không hoạt động")
        
        if not (self.project_dir / "deploy.prototxt").exists():
            errors.append("Không tìm thấy deploy.prototxt - Một số mô-đun có thể thất bại")
        
        if errors:
            self.log("[X] Lỗi Cài đặt:", "error")
            for error in errors:
                self.log(f"  - {error}", "error")
            self.log("")
        
        if warnings:
            self.log("[!] Cảnh báo Cài đặt:", "warning")
            for warning in warnings:
                self.log(f"  - {warning}", "warning")
            self.log("")
            self.log("[MẸO] Nhấp nút 'Ảnh Học sinh' để thêm ảnh học sinh")
            self.log("")
    
    def run_module(self, module_file):
        """Run a monitoring module"""
        if self.is_running:
            messagebox.showwarning("Mô-đun Đang chạy", 
                                  "Một mô-đun đang chạy. Vui lòng dừng nó trước.")
            return
        
        # Get camera source
        camera_arg = self.ip_cam_url.get() if self.camera_source.get() == "ipcam" else "0"
        
        module_path = self.project_dir / module_file
        if not module_path.exists():
            messagebox.showerror("Lỗi", f"Không tìm thấy tệp mô-đun: {module_file}")
            return
        
        self.log(f"\n{'='*60}")
        self.log(f"Đang khởi động: {module_file}")
        self.log(f"Nguồn camera: {self.get_camera_display_name()}")
        self.log(f"{'='*60}\n")
        self.log("Nhấn 'q' trong cửa sổ webcam để dừng\n")
        
        # Update UI
        self.is_running = True
        self.stop_btn.config(state=tk.NORMAL)
        self.update_status(f"Đang chạy: {module_file}", self.success_color)
        
        # Run module in separate thread with camera source
        thread = threading.Thread(target=self._run_process, 
                                 args=(module_path, camera_arg),
                                 daemon=True)
        thread.start()
    
    def _run_process(self, module_path, camera_source="0"):
        """Execute the module process"""
        try:
            # Create process with camera source argument
            self.current_process = subprocess.Popen(
                [str(self.python_path), str(module_path), camera_source],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                cwd=str(self.project_dir)
            )
            
            # Read output
            for line in self.current_process.stdout:
                self.log(line.rstrip())
            
            # Wait for completion
            self.current_process.wait()
            
            if self.current_process.returncode == 0:
                self.log("\n[OK] Mô-đun hoàn thành thành công")
            else:
                self.log(f"\n[!] Mô-đun thoát với mã: {self.current_process.returncode}")
        
        except Exception as e:
            self.log(f"\n[LỖI] Lỗi khi chạy mô-đun: {str(e)}", "error")
        
        finally:
            self.is_running = False
            self.root.after(0, self._reset_ui)
    
    def stop_module(self):
        """Stop the currently running module"""
        if self.current_process and self.is_running:
            try:
                self.current_process.terminate()
                self.current_process.wait(timeout=5)
                self.log("\n[DỪNG] Mô-đun đã dừng bởi người dùng")
            except subprocess.TimeoutExpired:
                self.current_process.kill()
                self.log("\n[DỪNG] Mô-đun đã bị buộc dừng")
            except Exception as e:
                self.log(f"\n[LỖI] Lỗi khi dừng mô-đun: {str(e)}", "error")
            
            self._reset_ui()
    
    def _reset_ui(self):
        """Reset UI after module stops"""
        self.stop_btn.config(state=tk.DISABLED)
        self.update_status("Sẵn sàng", self.success_color)
        self.is_running = False
        self.current_process = None
    
    def clear_log(self):
        """Clear the log area"""
        self.log_text.delete(1.0, tk.END)
        self.log("Đã xóa nhật ký console\n")
    
    def open_student_folder(self):
        """Open student images folder"""
        student_folder = self.project_dir / "student image"
        if student_folder.exists():
            os.startfile(student_folder)
        else:
            messagebox.showerror("Lỗi", "Không tìm thấy thư mục ảnh học sinh")
    
    def open_excel(self, excel_file):
        """Open Excel file with formatted data"""
        excel_path = self.project_dir / excel_file
        
        if not excel_path.exists():
            messagebox.showinfo("Thông báo", 
                              f"Tệp {excel_file} chưa được tạo.\n\n"
                              f"Vui lòng chạy mô-đun tương ứng trước để tạo dữ liệu.")
            return
        
        try:
            # Format Excel file before opening
            self.format_excel_file(excel_path)
            
            # Open Excel file with default application
            os.startfile(str(excel_path))
            self.log(f"\nĐã mở tệp: {excel_file}")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể mở tệp Excel:\n{str(e)}")
    
    def format_excel_file(self, excel_path):
        """Format Excel file for better readability"""
        try:
            from openpyxl import load_workbook
            from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
            
            wb = load_workbook(excel_path)
            ws = wb.active
            
            # Define styles
            header_fill = PatternFill(start_color="2196F3", end_color="2196F3", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=12)
            border = Border(
                left=Side(style='thin', color='CCCCCC'),
                right=Side(style='thin', color='CCCCCC'),
                top=Side(style='thin', color='CCCCCC'),
                bottom=Side(style='thin', color='CCCCCC')
            )
            
            # Format header row
            if ws.max_row > 0:
                for cell in ws[1]:
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                    cell.border = border
                
                # Format data rows
                for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
                    for idx, cell in enumerate(row):
                        cell.alignment = Alignment(horizontal='center', vertical='center')
                        cell.border = border
                        
                        # Alternate row colors for better readability
                        if cell.row % 2 == 0:
                            cell.fill = PatternFill(start_color="F5F5F5", end_color="F5F5F5", fill_type="solid")
                
                # Auto-adjust column widths
                for column in ws.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if cell.value:
                                max_length = max(max_length, len(str(cell.value)))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    ws.column_dimensions[column_letter].width = adjusted_width
                
                # Freeze header row
                ws.freeze_panes = 'A2'
            
            wb.save(excel_path)
        except Exception as e:
            # If formatting fails, just log it - don't prevent opening the file
            print(f"Warning: Could not format Excel file: {str(e)}")
    
    def show_help(self):
        """Show help dialog"""
        help_text = """
Hệ thống Giám sát Lớp học Thông minh - Trợ giúp Nhanh

📖 Cách Sử dụng:
1. Thêm ảnh học sinh vào thư mục 'student image'
   - Định dạng: ten_ho.jpg
   - Sử dụng ảnh rõ ràng, chụp thẳng

2. Nhấp nút mô-đun bất kỳ để bắt đầu giám sát

3. Nhấn 'q' trong cửa sổ webcam để dừng

4. Kiểm tra tệp Excel để xem dữ liệu ghi lại:
   • attendance.xlsx - Giơ tay
   • attention.xlsx - Theo dõi chú ý
   • emotion_attendance.xlsx - Cảm xúc
   • student_attendance.xlsx - Ngôn ngữ cơ thể

🔧 Khắc phục Sự cố:
• Webcam không hoạt động? Kiểm tra quyền camera
• Học sinh không được nhận dạng? Thêm ảnh rõ ràng
• Mô-đun gặp sự cố? Kiểm tra đã cài đặt đủ yêu cầu

Để được trợ giúp chi tiết, xem SETUP_GUIDE.md
        """
        
        help_window = tk.Toplevel(self.root)
        help_window.title("Trợ giúp")
        help_window.geometry("550x480")
        help_window.resizable(False, False)
        
        text = tk.Text(help_window, wrap=tk.WORD, padx=20, pady=20,
                      font=('Arial', 10))
        text.pack(fill=tk.BOTH, expand=True)
        text.insert(1.0, help_text)
        text.config(state=tk.DISABLED)
        
        close_btn = tk.Button(help_window, text="✕ Đóng",
                             command=help_window.destroy,
                             bg=self.primary_color, fg='white',
                             font=('Arial', 10, 'bold'),
                             relief=tk.FLAT,
                             cursor='hand2',
                             borderwidth=0,
                             activebackground='#1976D2',
                             activeforeground='white',
                             padx=30, pady=10)
        close_btn.pack(pady=15)
    
    def log(self, message, level="info"):
        """Add message to log"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.update()
    
    def update_status(self, text, color):
        """Update status bar"""
        self.status_label.config(text=f"● {text}", fg=color)

def main():
    """Main entry point"""
    root = tk.Tk()
    app = ClassroomMonitorApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()

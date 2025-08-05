import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from PIL import Image, ImageTk
import os
from plant_disease_prediction import PlantDiseasePredictor

# Dictionary mapping class indices to disease names (same as in predict_disease.py)
DISEASE_CLASSES = {
    0: "Pepper Bell Bacterial Spot",
    1: "Pepper Bell Healthy",
    2: "Potato Early Blight",
    3: "Potato Healthy",
    4: "Potato Late Blight",
    5: "Tomato Bacterial Spot",
    6: "Tomato Early Blight",
    7: "Tomato Healthy",
    8: "Tomato Late Blight",
    9: "Tomato Leaf Mold",
    10: "Tomato Septoria Leaf Spot",
    11: "Tomato Spider Mites",
    12: "Tomato Target Spot",
    13: "Tomato Mosaic Virus",
    14: "Tomato Yellow Leaf Curl Virus"
}

class PlantDiseaseGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Plant Disease Predictor")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize predictor
        self.model_path = 'best_model.h5'
        if os.path.exists(self.model_path):
            self.predictor = PlantDiseasePredictor(model_path=self.model_path)
        else:
            messagebox.showerror("Error", f"Model file '{self.model_path}' not found!")
            self.root.destroy()
            return
        
        # Create main frame
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(self.main_frame, 
                              text="Plant Disease Predictor", 
                              font=('Helvetica', 20, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=20)
        
        # Image display area
        self.image_frame = ttk.LabelFrame(self.main_frame, text="Image Preview", padding="10")
        self.image_frame.grid(row=1, column=0, columnspan=3, padx=10, pady=10, sticky="nsew")
        
        # Create a white background for image display
        self.canvas = tk.Canvas(self.image_frame, width=300, height=300, bg='white')
        self.canvas.grid(row=0, column=0, padx=10, pady=10)
        
        # Default text on canvas
        self.canvas.create_text(150, 150, text="Image preview will appear here", fill="gray")
        
        # Upload button with better styling
        style = ttk.Style()
        style.configure('Upload.TButton', font=('Helvetica', 12))
        self.upload_btn = ttk.Button(self.main_frame, 
                                   text="Upload Image", 
                                   command=self.upload_image,
                                   style='Upload.TButton')
        self.upload_btn.grid(row=2, column=0, columnspan=3, pady=20)
        
        # Results area
        self.result_frame = ttk.LabelFrame(self.main_frame, text="Prediction Results", padding="10")
        self.result_frame.grid(row=3, column=0, columnspan=3, padx=10, pady=10, sticky="nsew")
        
        self.result_label = ttk.Label(self.result_frame, 
                                    text="Upload an image to get prediction",
                                    font=('Helvetica', 12))
        self.result_label.grid(row=0, column=0, padx=10, pady=10)
        
        # Recommendations area
        self.rec_frame = ttk.LabelFrame(self.main_frame, text="Recommendations", padding="10")
        self.rec_frame.grid(row=4, column=0, columnspan=3, padx=10, pady=10, sticky="nsew")
        
        self.rec_label = ttk.Label(self.rec_frame, 
                                 text="Recommendations will appear here",
                                 font=('Helvetica', 12),
                                 wraplength=600)  # Allow text to wrap
        self.rec_label.grid(row=0, column=0, padx=10, pady=10)
        
        # Configure grid weights
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)
        self.main_frame.grid_rowconfigure(3, weight=1)
        self.main_frame.grid_rowconfigure(4, weight=1)
        
        # Store the current photo
        self.current_photo = None
        
    def resize_image(self, image):
        """Resize image maintaining aspect ratio"""
        # Get original dimensions
        width, height = image.size
        
        # Calculate aspect ratio
        aspect_ratio = width / height
        
        # Target size
        target_size = (300, 300)
        
        # Calculate new dimensions
        if width > height:
            new_width = target_size[0]
            new_height = int(new_width / aspect_ratio)
        else:
            new_height = target_size[1]
            new_width = int(new_height * aspect_ratio)
            
        # Resize image using ANTIALIAS (older version compatible)
        try:
            return image.resize((new_width, new_height), Image.ANTIALIAS)
        except:
            try:
                # For newer Pillow versions
                return image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            except:
                # Fallback to basic resize
                return image.resize((new_width, new_height))
        
    def upload_image(self):
        try:
            # Open file dialog
            file_path = filedialog.askopenfilename(
                title="Select Image",
                filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff")]
            )
            
            if not file_path:
                return
                
            # Clear canvas
            self.canvas.delete("all")
            
            # Open and resize image
            image = Image.open(file_path)
            image = self.resize_image(image)
            
            # Convert to PhotoImage and store reference
            self.current_photo = ImageTk.PhotoImage(image)
            
            # Calculate position to center image
            x = (300 - image.width) // 2
            y = (300 - image.height) // 2
            
            # Display image
            self.canvas.create_image(x, y, anchor=tk.NW, image=self.current_photo)
            
            # Make prediction
            result = self.predictor.predict(file_path)
            
            if 'error' in result:
                messagebox.showerror("Error", f"Error during prediction: {result['error']}")
                return
            
            # Get prediction results
            predicted_class = result['class']
            confidence = result['confidence'] * 100
            disease_name = DISEASE_CLASSES.get(predicted_class, "Unknown Disease")
            
            # Update results
            self.result_label.configure(
                text=f"Disease: {disease_name}\nConfidence: {confidence:.2f}%"
            )
            
            # Update recommendations
            if "Healthy" in disease_name:
                rec_text = "Plant is healthy! Continue with regular care."
            else:
                rec_text = "1. Isolate affected plants to prevent spread\n"
                rec_text += "2. Remove and destroy infected plant parts\n"
                rec_text += "3. Consider appropriate fungicide/pesticide\n"
                rec_text += "4. Improve air circulation around plants\n"
                rec_text += "5. Consult a local agricultural expert"
            
            self.rec_label.configure(text=rec_text)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error processing image: {str(e)}")
            # Reset canvas
            self.canvas.delete("all")
            self.canvas.create_text(150, 150, text="Image preview will appear here", fill="gray")

def main():
    try:
        root = tk.Tk()
        app = PlantDiseaseGUI(root)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("Error", f"Application error: {str(e)}")

if __name__ == "__main__":
    main() 
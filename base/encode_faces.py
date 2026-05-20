import os
import cv2
import face_recognition
import pickle
import numpy as np

def generate_encodings(known_folder):
    """
    Detailed face encoding generation with debugging
    """
    known_encodings = []
    known_names = []

    # Iterate through images in the known faces folder
    for filename in os.listdir(known_folder):
        if filename.endswith(('.jpg', '.jpeg', '.png')):
            # Extract name (remove file extension)
            name = os.path.splitext(filename)[0]
            
            # Full path to the image
            image_path = os.path.join(known_folder, filename)
            
            # Read the image
            image = cv2.imread(image_path)
            
            # Print image details for debugging
            print(f"Processing image: {filename}")
            print(f"Image shape: {image.shape}")
            
            # Convert to RGB (face_recognition uses RGB)
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Detect faces
            face_locations = face_recognition.face_locations(rgb_image)
            
            # Print face detection results
            print(f"Number of faces detected: {len(face_locations)}")
            
            if len(face_locations) == 0:
                print(f"WARNING: No faces detected in {filename}")
                continue
            
            # Encode detected faces
            face_encodings = face_recognition.face_encodings(rgb_image, face_locations)
            
            # Store encodings and names
            for encoding in face_encodings:
                known_encodings.append(encoding)
                known_names.append(name)
                print(f"Added encoding for: {name}")

            print(f"Face encodings generated: {len(face_encodings)}")

    
    return known_encodings, known_names

# Path to the folder containing known face images
KNOWN_FACES_FOLDER = 'known_faces'

# Generate and save encodings
known_encodings, known_names = generate_encodings(KNOWN_FACES_FOLDER)

# Save encodings to a pickle file
with open('known_face_encodings.pkl', 'wb') as f:
    pickle.dump((known_encodings, known_names), f)



print("\n--- Summary ---")
print(f"Total processed faces: {len(known_names)}")
print("Known names:", known_names)
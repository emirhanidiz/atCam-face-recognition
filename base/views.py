import os
import cv2
import pickle
import face_recognition
import numpy as np
import pandas as pd
from django.shortcuts import render
from django.http import StreamingHttpResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash

try:
    with open('known_face_encodings.pkl', 'rb') as f:
        known_encodings, known_names = pickle.load(f)
except FileNotFoundError:
    print("Error: Run the face encoding script first!")
    known_encodings, known_names = [], []

end = False
recognized_names = set()  


class VideoCamera:
    def __init__(self, tolerance=0.7):  
        self.video = cv2.VideoCapture(0)
        self.known_encodings = known_encodings
        self.known_names = known_names
        self.tolerance = tolerance 

    def __del__(self):
        self.video.release()

    def get_frame(self):
        success, frame = self.video.read()
        if not success:
            return None

        frame = cv2.flip(frame, 0)
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        
        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
        
        face_names = []
        
        for face_encoding in face_encodings:
            print(f"Comparing face encoding with known faces...") 
            matches = face_recognition.compare_faces(self.known_encodings, face_encoding, tolerance=self.tolerance)
            name = "Unknown"

            if True in matches:
                match_indices = [i for i, is_match in enumerate(matches) if is_match]
                face_distances = face_recognition.face_distance([self.known_encodings[i] for i in match_indices], face_encoding)

                best_match_index = match_indices[np.argmin(face_distances)]
                name = self.known_names[best_match_index]

            face_names.append(name)

            if name != "Unknown" and name not in recognized_names:
                recognized_names.add(name) 
        
        for (top, right, bottom, left), name in zip(face_locations, face_names):
            top *= 4
            right *= 4
            bottom *= 4
            left *= 4
            
            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            font = cv2.FONT_HERSHEY_DUPLEX
            cv2.putText(frame, name, (left + 6, bottom - 6), font, 1.0, (255, 255, 255), 1)

        ret, jpeg = cv2.imencode('.jpg', frame)
        return jpeg.tobytes()

    def stop_recognition(self):
        self.video.release()  

@login_required
def set_password(request):
    if not request.user.userprofile.is_password_set:  
        if request.method == 'POST':
            form = PasswordChangeForm(request.user, request.POST)
            if form.is_valid():
                user = form.save()
                update_session_auth_hash(request, user)  
                request.user.userprofile.is_password_set = True
                request.user.userprofile.save()
                return redirect('home')  
        else:
            form = PasswordChangeForm(request.user)

        return render(request, 'set_password.html', {'form': form})
    else:
        return redirect('home')  
    

@login_required
def home(request):
    if not request.user.userprofile.is_password_set:
        return redirect('set_password')  
    return render(request, 'home.html')


def start_recognition(request):
    return render(request, 'recognition.html')

def video_feed(request):
    camera = VideoCamera()
    
    def generate():
        while True:
            frame = camera.get_frame()
            if frame is None:
                break
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')

    return StreamingHttpResponse(generate(), 
        content_type='multipart/x-mixed-replace; boundary=frame')

def stop_recognition(request):
    camera = VideoCamera()
    camera.stop_recognition()

    df = pd.DataFrame({'Recognized Names': list(recognized_names)})

    media_path = os.path.join('media', 'recognized_faces.xlsx')
    df.to_excel(media_path, index=False)


    return render(request, 'finished.html', {'recognized_names': list(recognized_names)})

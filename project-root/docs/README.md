# Campus Event Management Platform (Prototype)

## This is the Start Guide Manual
1. Install Python 3.10+, Node 18+, and PostgreSQL
2. Please enable the virtual env
3. Follow the below steps to run the Admin web app server

(Django App)
```
cd backend
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
python manage.py runserver
```

The student is having front-end using react followed by Common API endpoint for communicating with the Admin web app

4. Student app
```
cd student-mobile-app
npm install
npm start

Here I am using Expo Go an React Native mobile app simulator 
Once the app starts after (npm start) please scan or enter the expo host number in the app

Make sure the network is good and backend is running 
Else please use Website console Mobile App view to see the Mobile View
```

## Notes
- Backend at http://127.0.0.1:8000/

Initially it will be http://127.0.0.1:8000/ you have to append the "admin" like this http://127.0.0.1:8000/admin/

- Student app at http://localhost:8081
- Use Django Admin for admin portal (Option A)


from django.shortcuts import render
from django.http import HttpResponse
from django.shortcuts import HttpResponseRedirect,redirect
from django.db import connection
import cv2
import numpy as np
from tensorflow.keras.models import load_model
import matplotlib
matplotlib.use('Agg')  # 👈 VERY IMPORTANT

import matplotlib.pyplot as plt

from  datetime import date 
from datetime import datetime
now = date.today()
today1=date.today()
import datetime
today_date = datetime.date.today()
today = today_date.strftime("%Y-%m-%d")
import datetime
tdate=datetime.date.today()
today=tdate.strftime("%Y-%m-%d")
todaym=tdate.strftime("%m")
import datetime
tdate=datetime.date.today()
today=tdate.strftime("%Y-%m-%d")
todaym=tdate.strftime("%m")


def emotion_detection(request):
    cursor = connection.cursor()
    eid = request.session["uid"]

    # Truncate the emotion table
    s = "TRUNCATE TABLE emotion"
    cursor.execute(s)
    connection.commit()
    

        # Load the pre-trained emotion recognition model
    emotion_model = load_model("emotion_recognition_model.h5")

    # Define emotion labels
    emotion_labels = ['angry', 'Stress', 'Stress', 'Not Stressed', 'sad', 'Not stressed', 'Stress']

    # Load the face cascade classifier
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

    # Start capturing video from the camera
    cap = cv2.VideoCapture(0)

    while True:
        # Capture frame-by-frame
        ret, frame = cap.read()
        
        # Convert frame to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces in the frame
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        
        for (x, y, w, h) in faces:
            # Extract the face ROI (Region of Interest)
            face_roi = gray[y:y+h, x:x+w]
            
            # Resize and preprocess the face ROI
            resized_face = cv2.resize(face_roi, (48, 48))
            
            # Convert grayscale image to RGB
            rgb_face = cv2.cvtColor(resized_face, cv2.COLOR_GRAY2RGB)
            
            # Normalize the image
            normalized_face = rgb_face / 255.0
            
            # Reshape the image to match the input shape of the model
            reshaped_face = np.expand_dims(normalized_face, axis=0)
            
            # Predict emotions using the pre-trained model
            preds = emotion_model.predict(reshaped_face)
            emotion_idx = np.argmax(preds)
            detected_emotion = emotion_labels[emotion_idx]
            
            # Overlay the predicted emotion label on the face
            cv2.putText(frame, detected_emotion, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
            # If stress is detected, save to the emotion table
            if detected_emotion == 'Stress':
                # Save the detected emotion to the database
               
                s1="insert into emotion(empcode,emotion,date) values('%s','%s','%s')"%(eid,detected_emotion,today)
                cursor.execute(s1)       
        # Display the resulting frame
        cv2.imshow('Emotion Recognition', frame)
        
        # Press 'q' to exit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release the capture and close all windows
    cap.release()
    cv2.destroyAllWindows()

    result = "Emotion detection triggered!"
    
    return render(request, 'emphome.html')

def emotionaview(request):
    cursor = connection.cursor()
    eid = request.GET.get('id')

    s = """
    SELECT emotion.empcode, emotion.date, employee.empname, emotion.emotion
    FROM emotion
    INNER JOIN employee ON emotion.empcode = employee.empcode
    WHERE emotion.empcode = %s AND emotion.emotion = 'Stress'
    GROUP BY emotion.empcode, emotion.date, employee.empname, emotion.emotion
    ORDER BY emotion.date DESC
    """
    cursor.execute(s, [eid])
    rs = cursor.fetchall()
    result_list = []
    for row in rs:
        w = {'empcode': row[0], 'date': row[1], 'empname': row[2], 'emotion': row[3]}
        result_list.append(w)
    return render(request, 'emotionaview.html', {'list': result_list})

def display(request):
	cur=connection.cursor()
	list=[]
	list1=[]
	pp=[]
	today = datetime.now()
	cmonth=today.month
	s="select count(*) as cnt, count(*)*100/(select count(*) from employee where empcode in (select empcode from employee where dname='%s'  )) as per,EXTRACT(Month from sdate) as mn from survey where empcode in (select empcode from employee where dname='%s') and attr='Might Not Leave' group by EXTRACT(Month from sdate) "%(request.GET['id'],request.GET['id'])
	print(s)
	cur.execute(s)
	rs=cur.fetchall()
	for row in rs:
		w={'cnt':row[0],'per':round(row[1]),'mn':row[2]}
		list.append(w)
	s="select count(*) as cnt, count(*)*100/(select count(*) from employee where empcode in (select empcode from employee where dname='%s' )) as per,EXTRACT(Month from sdate) as mn from survey where empcode in (select empcode from employee where dname='%s') and attr='Might Leave' group by EXTRACT(Month from sdate) "%(request.GET['id'],request.GET['id'])
	print(s)
	cur.execute(s)
	rs=cur.fetchall()
	for row in rs:
		w={'cnt':row[0],'per':round(row[1]),'mn':row[2]}
		list1.append(w)
	
	s="select count(*) as cnt, count(*)*100/(select count(*) from employee where empcode in (select empcode from employee where dname='%s')) as per,EXTRACT(Month from sdate) as mn from survey where EXTRACT(Month from sdate)='%s' and empcode in (select empcode from employee where dname='%s') and attr='Might Not Leave' group by EXTRACT(Month from sdate) "%(request.GET['id'],cmonth,request.GET['id'])
	cur.execute(s)
	if(cur.rowcount>0):
		rs=cur.fetchall()
		for row in rs:
			pp.append(row[0])
			print(row[0])
	else:
		pp.append(0)
	s="select count(*) as cnt, count(*)*100/(select count(*) from employee where empcode in (select empcode from employee where dname='%s')) as per,EXTRACT(Month from sdate) as mn from survey where EXTRACT(Month from sdate)='%s' and empcode in (select empcode from employee where dname='%s') and attr='Might Leave' group by EXTRACT(Month from sdate) "%(request.GET['id'],cmonth,request.GET['id'])
	print(s)
	cur.execute(s)
	if(cur.rowcount>0):
		rs=cur.fetchall()
		for row in rs:
			pp.append(row[0])
			print(row[0])
	else:
		pp.append(0)
	objects = ['Might Leave','Might Not Leave']
	y_pos = np.arange(len(objects))
	qty = pp
	plt.bar(y_pos, qty, align='center', alpha=0.5)
	plt.xticks(y_pos, objects)
	plt.ylabel('Attrition Level')
	#plt.xlabel('MIght Not leave','Might Leave')
	plt.title('Attrition Level')
	plt.show()
	plt.savefig('D:\python prjcts 3.9\empattritionv1\empattritionv1empattrition/media/pictures/barchart.png')
	
	return render(request,'display.html',{'list':list,'list1':list1})

def userreg(request):
    return render(request,'userreg.html')
def index(request):
    return render(request,'index.html')
def adminhome(request):
    return render(request,'adminhome.html')
def work(request):
    cur = connection.cursor()
    
    # Fetch data from the work table
    s = "SELECT * FROM work"
    cur.execute(s)
    work_list = []
    rs = cur.fetchall()
    for row in rs:
        try:
            w = {'wid': row[0], 'wname': row[1], 'wdes': row[2], 'ldate': row[3], 'wtype': row[4], 'client': row[5], 'status': row[6], 'dname': row[7]}
            work_list.append(w)
        except IndexError:
            print("IndexError at work table row:", row)
    
    # Fetch data from the employee table
    emp_list = []
    s = "SELECT * FROM employee"
    cur.execute(s)
    rs = cur.fetchall()
    for row in rs:
        try:
            w = {'empcode': row[0], 'empname': row[1], 'adr': row[2], 'dist': row[3], 'pincode': row[4], 'phno': row[5], 'email': row[6], 'gender': row[7], 'qua': row[8], 'desig': row[9], 'dname': row[10], 'dob': row[11], 'doj': row[12]}
            emp_list.append(w)
        except IndexError:
            print("IndexError at employee table row:", row)
    
    # Fetch data from the dept table
    dept_list = []
    s = "SELECT * FROM dept"
    cur.execute(s)
    rs = cur.fetchall()
    for row in rs:
        try:
            w = {'dname': row[0]}
            dept_list.append(w)
        except IndexError:
            print("IndexError at dept table row:", row)
    
    return render(request, 'work.html', {'list': work_list, 'emp': emp_list, 'dlist': dept_list})

def task(request):
	cur=connection.cursor()
	s="select * from task where wid=%s"%(request.GET['id'])
	cur.execute(s)
	list=[]
	rs=cur.fetchall()
	for row in rs:
		w={'tid':row[0],'tname':row[1],'tdes':row[2],'ldate':row[3],'wid':row[4],'empcode':row[5],'status':row[6]}
		list.append(w)
	emp=[]
	s="select * from employee where dname=(select dname from work where wid=%s)"%(request.GET['id'])
	print(s)
	cur.execute(s)
	rs=cur.fetchall()
	for row in rs:
		w={'empcode':row[0],'empname':row[1],'adr':row[2],'dist':row[3],'pincode':row[4],'phno':row[5],'email':row[6],'gender':row[7],'qua':row[8],'desig':row[9],'dname':row[10],'dob':row[11],'doj':row[12]}
		emp.append(w)
	return render(request,'task.html',{'list':list,'emp':emp,'wid':request.GET['id']})

def vtask(request):
	cur=connection.cursor()
	s="select * from work where empcode='%s'"%(request.session['uid'])
	cur.execute(s)
	list=[]
	rs=cur.fetchall()
	for row in rs:
		w={'wid':row[0],'wname':row[1],'wdes':row[2],'ldate':row[3],'wtype':row[4],'client':row[5],'empcode':row[6],'status':row[7]}
		list.append(w)
	emp=[]
	s="select * from employee "
	print(s)
	cur.execute(s)
	rs=cur.fetchall()
	for row in rs:
		w={'empcode':row[0],'empname':row[1],'adr':row[2],'dist':row[3],'pincode':row[4],'phno':row[5],'email':row[6],'gender':row[7],'qua':row[8],'desig':row[9],'dname':row[10],'dob':row[11],'doj':row[12]}
		emp.append(w)
	return render(request,'vwork.html',{'list':list})
def vwork(request):
	cur=connection.cursor()
	s="select * from task where empcode='%s'"%(request.session['uid'])
	cur.execute(s)
	list=[]
	rs=cur.fetchall()
	for row in rs:
		w={'tid':row[0],'tname':row[1],'tdes':row[2],'ldate':row[3],'wid':row[4],'empcode':row[5],'status':row[6]}
		list.append(w)
	emp=[]
	s="select * from employee "
	print(s)
	cur.execute(s)
	rs=cur.fetchall()
	for row in rs:
		w={'empcode':row[0],'empname':row[1],'adr':row[2],'dist':row[3],'pincode':row[4],'phno':row[5],'email':row[6],'gender':row[7],'qua':row[8],'desig':row[9],'dname':row[10],'dob':row[11],'doj':row[12]}
		emp.append(w)
	return render(request,'vwork.html',{'list':list})

def emphome(request):
    return render(request,'emphome.html')
def loginv(request):
    return render(request,'loginv.html')

from datetime import date

def attrition(request):
    cur = connection.cursor()

    # Check if survey is already submitted
    s = "SELECT * FROM survey WHERE empcode=%s AND month=%s"
    cur.execute(s, [request.session['uid'], todaym])

    if cur.rowcount > 0:
        rs = cur.fetchall()
        at = rs[0][2]  # assuming attrition value is in column 2
        if at != 'Nil':
            msg = "<script>alert('Attrition Survey Attended for this month');window.location='/emphome/'</script>"
            return HttpResponse(msg)

    # Fetch employee details: education, gender, dob
    cur.execute("SELECT qua, gender, dob FROM employee WHERE empcode=%s", [request.session['uid']])
    row = cur.fetchone()

    education_text = row[0] if row else ""
    gender_value = row[1] if row else ""
    dob = row[2] if row else None

    # Calculate age from dob
    if dob:
        today = date.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    else:
        age = ""

    # Render template with prefilled values
    return render(request, 'attrition.html', {
        "education_text": education_text,
        "gender_value": gender_value,
        "age": age
    })

def depression(request):
	cur=connection.cursor()
	dp=""
	s="select * from survey where empcode='%s' and month=%s"%(request.session['uid'],todaym)
	cur.execute(s)
	if(cur.rowcount>0):
		rs=cur.fetchall()
		for r in rs:
			dp=r[3]
		if(dp!='Nil'):
			msg="<script>alert('mental Health Survey Attended for this month');window.location='/emphome/'</script>"
			return HttpResponse(msg)
		else:
			return render(request,'depression.html')
	else:
		return render(request,'depression.html')
def vanalysis(request):
	cur=connection.cursor()
	list=[]
	s="select *from survey where empcode='%s' order by srid desc"%(request.GET['id'])
	cur.execute(s)
	rs=cur.fetchall()
	for row in rs:
		w={'srid':row[0],'empcode':row[1],'attr':row[2],'depr':row[3],'sdate':row[4]}
		list.append(w)
	return render(request,'vanalysis.html',{'list':list})
def veanalysis(request):
    cur = connection.cursor()
    data = []

    empcode = request.session['uid']  # logged-in employee only

    sql = """
        SELECT srid, empcode, attr, depr, sdate
        FROM survey
        WHERE empcode = %s
        ORDER BY srid DESC
    """
    cur.execute(sql, [empcode])
    rs = cur.fetchall()

    for row in rs:
        data.append({
            'srid': row[0],
            'empcode': row[1],
            'attr': row[2],
            'depr': row[3],
            'sdate': row[4]
        })

    return render(request, 'veanalysis.html', {'list': data})
from datetime import datetime
def staction(request):
	cur=connection.cursor()
	st=request.GET['st']
	wid=request.GET['wid']

	cur.execute("update task set status='%s' where tid=%s"%(st,wid))
	msg="<script>alert('updated');window.location='/vwork/'</script>"
	return HttpResponse(msg)
def waction(request):
	cur=connection.cursor()
	wn=request.GET['wn']
	des=request.GET['des']
	dt=request.GET['dt']
	wt=request.GET['wt']
	
	dn=request.GET['dn']
	# emp=request.GET['emp']
	clnt=request.GET['clnt']
	cur.execute("insert into work (wname,wdes,ldate,wtype,client,status,dname) values('%s','%s','%s','%s','%s','','%s')"%(wn,des,dt,wt,clnt,dn))
	msg="<script>alert('Added');window.location='/work/'</script>"
	return HttpResponse(msg)

def taction(request):
	cur=connection.cursor()
	wn=request.GET['wn']
	des=request.GET['des']
	dt=request.GET['dt']
	wid=request.GET['wid']
	emp=request.GET['emp']
	# clnt=request.GET['clnt']
	cur.execute("insert into task (tname,tdes,ldate,wid,empcode,status) values('%s','%s','%s','%s','%s','')"%(wn,des,dt,wid,emp))
	msg="<script>alert('Added');window.location='/work/'</script>"
	return HttpResponse(msg)
def department(request):
	cur=connection.cursor()
	list=[]
	s="select *from dept"
	cur.execute(s)
	rs=cur.fetchall()
	for row in rs:
		w={'dname':row[0]}
		list.append(w)
	return render(request,'department.html',{'list':list})

def deptaction(request):
	cur=connection.cursor()
	dname=request.GET['cname']
	cur.execute("insert into dept (dname) values('%s')"%(dname))
	msg="<script>alert('Added');window.location='/department/'</script>"
	return HttpResponse(msg)

def deldept(request):
	cur=connection.cursor()
	dname=request.GET['id']
	cur.execute("delete from dept where dname='%s'"%(dname))
	msg="<script>alert('Deleted');window.location='/department/'</script>"
	return HttpResponse(msg)

def deltask(request):
	cur=connection.cursor()
	dname=request.GET['id']
	cur.execute("delete from task where tid='%s'"%(dname))
	msg="<script>alert('Deleted');window.location='/work/'</script>"
	return HttpResponse(msg)

def employee(request):
	cur=connection.cursor()
	dn=request.GET['id']
	list=[]
	s="select * from employee where dname='%s'"%(dn)
	print(s)
	cur.execute(s)
	rs=cur.fetchall()
	for row in rs:
		w={'empcode':row[0],'empname':row[1],'adr':row[2],'dist':row[3],'pincode':row[4],'phno':row[5],'email':row[6],'gender':row[7],'qua':row[8],'desig':row[9],'dname':row[10],'dob':row[11],'doj':row[12]}
		list.append(w)
	return render(request,'employee.html',{'list':list,'dn':dn})

def empaction(request):
	cur=connection.cursor()
	ec=request.GET['ec']
	en=request.GET['en']
	ea=request.GET['ea']
	ed=request.GET['ed']
	pn=request.GET['pn']
	ph=request.GET['ph']
	em=request.GET['em']
	g=request.GET['g']
	ds=request.GET['ds']
	qu=request.GET['qu']
	dn=request.GET['dn']
	dob=request.GET['dob']
	doj=request.GET['doj']

	cur.execute("insert into employee (empcode,empname,adr,dist,pincode,phno,email,gender,qua,desig,dname,dob,doj) values('%s','%s','%s','%s','%s','%s','%s','%s','%s','%s','%s','%s','%s')"%(ec,en,ea,ed,pn,ph,em,g,qu,ds,dn,dob,doj))
	sql3="insert into login(uid,uname,upass,utype) values('%s','%s','%s','emp')"%(ec,em,ec)
	cur.execute(sql3)
	msg="<script>alert('Added');window.location='/department/'</script>"
	return HttpResponse(msg)

def delemp(request):
	cur=connection.cursor()
	dname=request.GET['id']
	cur.execute("delete from employee where empcode='%s'"%(dname))
	msg="<script>alert('Deleted');window.location='/department/'</script>"
	return HttpResponse(msg)

def logout(request):
	try:
		del request.session['uid']
		del request.session['utype']
	except:
		pass
	return HttpResponse("<script>alert('you are logged out');window.location='/loginv/';</script>")

	

def searchlogin(request):
	cursor=connection.cursor()
	p=request.POST['uname']
	q=request.POST['upass']
	sql2="select * from login where uname='%s' and upass='%s'"%(p,q)
	cursor.execute(sql2)
	result=cursor.fetchall()
	if(cursor.rowcount) > 0:
		sql3="select * from login where uname='%s' and upass='%s' "%(p,q)
		cursor.execute(sql3)
		result1=cursor.fetchall()
		for row in result1:
			request.session['uid']=row[0]
			request.session['uname']=row[1]
			request.session['upass']=row[2]
			request.session['utype']=row[3]
		#return HttpResponse(request.session['utype'])
		if(request.session['utype']=='admin'): 
			return render(request,'adminhome.html')
		
		elif(request.session['utype']=='emp'):
			return render(request,'emphome.html')
	else:
		html="<script>alert('invalid password and username');window.location='/loginv/';</script>"
		return HttpResponse(html)

def custregaction(request):
    db=connection.cursor()
    fn=request.GET['fname']
    ln=request.GET['lname']
    h=request.GET['hname']
    c=request.GET['city']
    pn=request.GET['pin']   
    em=request.GET['eml']
    psw=request.GET['psw']
    ut='customer'
    sql="insert into custreg(fname,lname,hname,city,pin,eml) values('%s','%s','%s','%s','%s','%s')"%(fn,ln,h,c,pn,em)
    db.execute(sql)
    sql1="select max(cid) as cid from custreg"
    db.execute(sql1)
    rs=db.fetchall()
    for row in rs:
        sql3="insert into login(uname,upass,utype) values('%s','%s','%s')"%(em,psw,ut)
        db.execute(sql3)
    msg="<script>alert('sucess');window.location='/index/';</script>"
    return HttpResponse(msg)

import pickle
import numpy as np
import scipy as sp
import pandas as pd
model = pickle.load (open ('C:/Users/ARYA PRADEEP/Desktop/Employee stress detection/Employee stress detection/empattritionv1 (1)/empattritionv1/empattritionv1/empapp/model.pkl','rb'))
def predict(request):
	"""
    For rendering results on HTML GUI
    """
	Age = request.GET["Age"]
	BusinessTravel = request.GET['BusinessTravel']
	DailyRate = request.GET['Daily Rate']
	Department = request.GET['Department']
	DistanceFromHome = request.GET["Distance From Home"]
	Education = request.GET["Education"]
	EducationField = request.GET['education_field']
	EnvironmentSatisfaction = request.GET["Environment Satisfaction"]
	Gender = request.GET['Gender']
	HourlyRate = request.GET["Hourly Rate"]
	JobInvolvement = request.GET["Environment Satisfaction"]
	JobLevel = request.GET["Job Level"]
	JobRole = request.GET['Job Role']
	JobSatisfaction = request.GET["Job Satisfaction"]
	MaritalStatus = request.GET['Marital Status']
	MonthlyIncome = request.GET["Monthly Income"]
	NumCompaniesWorked = request.GET["Number of Companies Worked in"]
	OverTime = request.GET['Over Time']
	PerformanceRating = request.GET["Performance Rating"]
	RelationshipSatisfaction = request.GET["Relationship Satisfaction"]
	StockOptionLevel = request.GET["Stock Option Level"]
	TotalWorkingYears = request.GET["Total Working Years"]
	TrainingTimesLastYear = request.GET["Training Times Last Year"]
	WorkLifeBalance = request.GET["Work Life Balance"]
	YearsAtCompany = request.GET["Years At Company"]
	YearsInCurrentRole = request.GET["Years In Current Role"]
	YearsSinceLastPromotion = request.GET["Years Since Last Promotion"]
	YearsWithCurrManager = request.GET["Years With Curr Manager"]

	dict = {
        'Age': int (Age),
        'BusinessTravel': str (BusinessTravel),
        'DailyRate': int (DailyRate),
        'Department': Department,
        'DistanceFromHome': int (DistanceFromHome),
        'Education': Education,
        'EducationField': str (EducationField),
        'EnvironmentSatisfaction': int (EnvironmentSatisfaction),
        'Gender': str (Gender),
        'HourlyRate': int (HourlyRate),
        'JobInvolvement': int (JobInvolvement),
        'JobLevel': int (JobLevel),
        'JobRole': JobRole,
        'JobSatisfaction': int (JobSatisfaction),
        'MaritalStatus': str (MaritalStatus),
        'MonthlyIncome': int (MonthlyIncome),
        'NumCompaniesWorked': int (NumCompaniesWorked),
        'OverTime': str (OverTime),
        'PerGETanceRating': int (PerformanceRating),
        'RelationshipSatisfaction': int (RelationshipSatisfaction),
        'StockOptionLevel': StockOptionLevel,
        'TotalWorkingYears': int (TotalWorkingYears),
        'TrainingTimesLastYear': TrainingTimesLastYear,
        'WorkLifeBalance': int (WorkLifeBalance),
        'YearsAtCompany': int (YearsAtCompany),
        'YearsInCurrentRole': int (YearsInCurrentRole),
        'YearsSinceLastPromotion': int (YearsSinceLastPromotion),
        'YearsWithCurrManager': int (YearsWithCurrManager)
    }
	df = pd.DataFrame ([dict])
	df['Total_Satisfaction'] = (df['EnvironmentSatisfaction'] +
                                df['JobInvolvement'] +
                                df['JobSatisfaction'] +
                                df['RelationshipSatisfaction'] +
                                df['WorkLifeBalance']) / 5
	
	# Drop Columns
	df.drop (
        ['EnvironmentSatisfaction','JobInvolvement','JobSatisfaction','RelationshipSatisfaction','WorkLifeBalance'],
        axis=1,inplace=True)

	# Convert Total satisfaction into boolean
	df['Total_Satisfaction_bool'] = df['Total_Satisfaction'].apply (lambda x: 1 if x >= 2.8 else 0)
	df.drop ('Total_Satisfaction',axis=1,inplace=True)
	
	# It can be observed that the rate of attrition of employees below age of 35 is high
	df['Age_bool'] = df['Age'].apply (lambda x: 1 if x < 35 else 0)
	df.drop ('Age',axis=1,inplace=True)
	
	# It can be observed that the employees are more likey the drop the job if dailyRate less than 800
	df['DailyRate_bool'] = df['DailyRate'].apply (lambda x: 1 if x < 800 else 0)
	df.drop ('DailyRate',axis=1,inplace=True)
	
	# Employees working at R&D Department have higher attrition rate
	df['Department_bool'] = df['Department'].apply (lambda x: 1 if x == 'Research & Development' else 0)
	df.drop ('Department',axis=1,inplace=True)
	
	# Rate of attrition of employees is high if DistanceFromHome > 10
	df['DistanceFromHome_bool'] = df['DistanceFromHome'].apply (lambda x: 1 if x > 10 else 0)
	df.drop ('DistanceFromHome',axis=1,inplace=True)
	
	# Employees are more likey to drop the job if the employee is working as Laboratory Technician
	df['JobRole_bool'] = df['JobRole'].apply (lambda x: 1 if x == 'Laboratory Technician' else 0)
	df.drop ('JobRole',axis=1,inplace=True)
	
	# Employees are more likey to the drop the job if the employee's hourly rate < 65
	df['HourlyRate_bool'] = df['HourlyRate'].apply (lambda x: 1 if x < 65 else 0)
	df.drop ('HourlyRate',axis=1,inplace=True)
	
	# Employees are more likey to the drop the job if the employee's MonthlyIncome < 4000
	df['MonthlyIncome_bool'] = df['MonthlyIncome'].apply (lambda x: 1 if x < 4000 else 0)
	df.drop ('MonthlyIncome',axis=1,inplace=True)

	# Rate of attrition of employees is high if NumCompaniesWorked < 3
	df['NumCompaniesWorked_bool'] = df['NumCompaniesWorked'].apply (lambda x: 1 if x > 3 else 0)
	df.drop ('NumCompaniesWorked',axis=1,inplace=True)

	# Employees are more likey to the drop the job if the employee's TotalWorkingYears < 8
	df['TotalWorkingYears_bool'] = df['TotalWorkingYears'].apply (lambda x: 1 if x < 8 else 0)
	df.drop ('TotalWorkingYears',axis=1,inplace=True)
	
	# Employees are more likey to the drop the job if the employee's YearsAtCompany < 3
	df['YearsAtCompany_bool'] = df['YearsAtCompany'].apply (lambda x: 1 if x < 3 else 0)
	df.drop ('YearsAtCompany',axis=1,inplace=True)
	
	# Employees are more likey to the drop the job if the employee's YearsInCurrentRole < 3
	df['YearsInCurrentRole_bool'] = df['YearsInCurrentRole'].apply (lambda x: 1 if x < 3 else 0)
	df.drop ('YearsInCurrentRole',axis=1,inplace=True)
	
	# Employees are more likely to the drop the job if the employee's YearsSinceLastPromotion < 1
	df['YearsSinceLastPromotion_bool'] = df['YearsSinceLastPromotion'].apply (lambda x: 1 if x < 1 else 0)
	df.drop ('YearsSinceLastPromotion',axis=1,inplace=True)
	
	# Employees are more likely to the drop the job if the employee's YearsWithCurrManager < 1
	df['YearsWithCurrManager_bool'] = df['YearsWithCurrManager'].apply (lambda x: 1 if x < 1 else 0)
	df.drop ('YearsWithCurrManager',axis=1,inplace=True)
	# Convert Categorical to Numerical
	# Buisness Travel
	if BusinessTravel == 'Rarely':
		df['BusinessTravel_Rarely'] = 1
		df['BusinessTravel_Frequently'] = 0
		df['BusinessTravel_No_Travel'] = 0
	elif BusinessTravel == 'Frequently':
		df['BusinessTravel_Rarely'] = 0
		df['BusinessTravel_Frequently'] = 1
		df['BusinessTravel_No_Travel'] = 0
	else:
		df['BusinessTravel_Rarely'] = 0
		df['BusinessTravel_Frequently'] = 0
		df['BusinessTravel_No_Travel'] = 1
	df.drop ('BusinessTravel',axis=1,inplace=True)

    # Education
	if Education == 1:
		df['Education_1'] = 1
		df['Education_2'] = 0
		df['Education_3'] = 0
		df['Education_4'] = 0
		df['Education_5'] = 0
	elif Education == 2:
		df['Education_1'] = 0
		df['Education_2'] = 1
		df['Education_3'] = 0
		df['Education_4'] = 0
		df['Education_5'] = 0
	elif Education == 3:
		df['Education_1'] = 0
		df['Education_2'] = 0
		df['Education_3'] = 1
		df['Education_4'] = 0
		df['Education_5'] = 0
	elif Education == 4:
		df['Education_1'] = 0
		df['Education_2'] = 0
		df['Education_3'] = 0
		df['Education_4'] = 1
		df['Education_5'] = 0
	else:
		df['Education_1'] = 0
		df['Education_2'] = 0
		df['Education_3'] = 0
		df['Education_4'] = 0
		df['Education_5'] = 1
	df.drop ('Education',axis=1,inplace=True)

    # EducationField
	if EducationField == 'Life Sciences':
		df['EducationField_Life_Sciences'] = 1
		df['EducationField_Medical'] = 0
		df['EducationField_Marketing'] = 0
		df['EducationField_Technical_Degree'] = 0
		df['Education_Human_Resources'] = 0
		df['Education_Other'] = 0
	elif EducationField == 'Medical':
		df['EducationField_Life_Sciences'] = 0
		df['EducationField_Medical'] = 1
		df['EducationField_Marketing'] = 0
		df['EducationField_Technical_Degree'] = 0
		df['Education_Human_Resources'] = 0
		df['Education_Other'] = 0
	elif EducationField == 'Marketing':
		df['EducationField_Life_Sciences'] = 0
		df['EducationField_Medical'] = 0
		df['EducationField_Marketing'] = 1
		df['EducationField_Technical_Degree'] = 0
		df['Education_Human_Resources'] = 0
		df['Education_Other'] = 0
	elif EducationField == 'Technical Degree':
		df['EducationField_Life_Sciences'] = 0
		df['EducationField_Medical'] = 0
		df['EducationField_Marketing'] = 0
		df['EducationField_Technical_Degree'] = 1
		df['Education_Human_Resources'] = 0
		df['Education_Other'] = 0
	elif EducationField == 'Human Resources':
		df['EducationField_Life_Sciences'] = 0
		df['EducationField_Medical'] = 0
		df['EducationField_Marketing'] = 0
		df['EducationField_Technical_Degree'] = 0
		df['Education_Human_Resources'] = 1
		df['Education_Other'] = 0
	else:
		df['EducationField_Life_Sciences'] = 0
		df['EducationField_Medical'] = 0
		df['EducationField_Marketing'] = 0
		df['EducationField_Technical_Degree'] = 0
		df['Education_Human_Resources'] = 1
		df['Education_Other'] = 1
	df.drop ('EducationField',axis=1,inplace=True)

	# Gender
	if Gender == 'Male':
		df['Gender_Male'] = 1
		df['Gender_Female'] = 0
	else:
		df['Gender_Male'] = 0
		df['Gender_Female'] = 1
	df.drop ('Gender',axis=1,inplace=True)

	# Marital Status
	if MaritalStatus == 'Married':
		df['MaritalStatus_Married'] = 1
		df['MaritalStatus_Single'] = 0
		df['MaritalStatus_Divorced'] = 0
	elif MaritalStatus == 'Single':
		df['MaritalStatus_Married'] = 0
		df['MaritalStatus_Single'] = 1
		df['MaritalStatus_Divorced'] = 0
	else:
		df['MaritalStatus_Married'] = 0
		df['MaritalStatus_Single'] = 0
		df['MaritalStatus_Divorced'] = 1
	df.drop ('MaritalStatus',axis=1,inplace=True)
	
	if OverTime == 'Yes':
		df['OverTime_Yes'] = 1
		df['OverTime_No'] = 0
	else:
		df['OverTime_Yes'] = 0
		df['OverTime_No'] = 1
	df.drop ('OverTime',axis=1,inplace=True)

    # Stock Option Level
	if StockOptionLevel == 0:
		df['StockOptionLevel_0'] = 1
		df['StockOptionLevel_1'] = 0
		df['StockOptionLevel_2'] = 0
		df['StockOptionLevel_3'] = 0
	elif StockOptionLevel == 1:
		df['StockOptionLevel_0'] = 0
		df['StockOptionLevel_1'] = 1
		df['StockOptionLevel_2'] = 0
		df['StockOptionLevel_3'] = 0
	elif StockOptionLevel == 2:
		df['StockOptionLevel_0'] = 0
		df['StockOptionLevel_1'] = 0
		df['StockOptionLevel_2'] = 1
		df['StockOptionLevel_3'] = 0
	else:
		df['StockOptionLevel_0'] = 0
		df['StockOptionLevel_1'] = 0
		df['StockOptionLevel_2'] = 0
		df['StockOptionLevel_3'] = 1
	df.drop ('StockOptionLevel',axis=1,inplace=True)
	# Training Time Last Year
	if TrainingTimesLastYear == 0:
		df['TrainingTimesLastYear_0'] = 1
		df['TrainingTimesLastYear_1'] = 0
		df['TrainingTimesLastYear_2'] = 0
		df['TrainingTimesLastYear_3'] = 0
		df['TrainingTimesLastYear_4'] = 0
		df['TrainingTimesLastYear_5'] = 0
		df['TrainingTimesLastYear_6'] = 0
	elif TrainingTimesLastYear == 1:
		df['TrainingTimesLastYear_0'] = 0
		df['TrainingTimesLastYear_1'] = 1
		df['TrainingTimesLastYear_2'] = 0
		df['TrainingTimesLastYear_3'] = 0
		df['TrainingTimesLastYear_4'] = 0
		df['TrainingTimesLastYear_5'] = 0
		df['TrainingTimesLastYear_6'] = 0
	elif TrainingTimesLastYear == 2:
		df['TrainingTimesLastYear_0'] = 0
		df['TrainingTimesLastYear_1'] = 0
		df['TrainingTimesLastYear_2'] = 1
		df['TrainingTimesLastYear_3'] = 0
		df['TrainingTimesLastYear_4'] = 0
		df['TrainingTimesLastYear_5'] = 0
		df['TrainingTimesLastYear_6'] = 0
	elif TrainingTimesLastYear == 3:
		df['TrainingTimesLastYear_0'] = 0
		df['TrainingTimesLastYear_1'] = 0
		df['TrainingTimesLastYear_2'] = 0
		df['TrainingTimesLastYear_3'] = 1
		df['TrainingTimesLastYear_4'] = 0
		df['TrainingTimesLastYear_5'] = 0
		df['TrainingTimesLastYear_6'] = 0
	elif TrainingTimesLastYear == 4:
		df['TrainingTimesLastYear_0'] = 0
		df['TrainingTimesLastYear_1'] = 0
		df['TrainingTimesLastYear_2'] = 0
		df['TrainingTimesLastYear_3'] = 0
		df['TrainingTimesLastYear_4'] = 1
		df['TrainingTimesLastYear_5'] = 0
		df['TrainingTimesLastYear_6'] = 0
	elif TrainingTimesLastYear == 5:
		df['TrainingTimesLastYear_0'] = 0
		df['TrainingTimesLastYear_1'] = 0
		df['TrainingTimesLastYear_2'] = 0
		df['TrainingTimesLastYear_3'] = 0
		df['TrainingTimesLastYear_4'] = 0
		df['TrainingTimesLastYear_5'] = 1
		df['TrainingTimesLastYear_6'] = 0
	else:
		df['TrainingTimesLastYear_0'] = 0
		df['TrainingTimesLastYear_1'] = 0
		df['TrainingTimesLastYear_2'] = 0
		df['TrainingTimesLastYear_3'] = 0
		df['TrainingTimesLastYear_4'] = 0
		df['TrainingTimesLastYear_5'] = 0
		df['TrainingTimesLastYear_6'] = 1
	df.drop ('TrainingTimesLastYear',axis=1,inplace=True)
	prediction = model.predict (df)
	pt=""
	if prediction == 0:
		pt='Might Not Leave'
		
	else:
		pt='Might Leave'
		
	cur=connection.cursor()
	at=""
	s="select * from survey where empcode='%s' and month=%s"%(request.session['uid'],todaym)
	cur.execute(s)
	if(cur.rowcount>0):
		rs=cur.fetchall()
		for r in rs:
			at=r[2]
		if(at == 'Nil'):
			cur.execute("update survey set attr='%s' where empcode='%s' and month=%s"%(pt,request.session['uid'],todaym))
			msg="<script>alert('Done');window.location='/emphome/';</script>"
			return HttpResponse(msg)   
	else:
		cur.execute("insert into survey (empcode,attr,depr,sdate,month) values('%s','%s','Nil','%s','%s')"%(request.session['uid'],pt,today,todaym))
		return render (request,'emphome.html')

def dpract(request):
	cur=connection.cursor()
	q1=int(request.GET['Q1'])
	q2=int(request.GET['Q2'])
	q3=int(request.GET['Q3'])
	q4=int(request.GET['Q4'])
	q5=int(request.GET['Q5'])
	q6=int(request.GET['Q6'])
	q7=int(request.GET['Q7'])
	q8=int(request.GET['Q8'])
	q9=int(request.GET['Q9'])
	q10=int(request.GET['Q10'])

	q11=int(request.GET['Q11'])
	q12=int(request.GET['Q12'])
	q13=int(request.GET['Q13'])
	q14=int(request.GET['Q14'])
	q15=int(request.GET['Q15'])
	q16=int(request.GET['Q16'])
	q17=int(request.GET['Q17'])
	q18=int(request.GET['Q18'])
	q19=int(request.GET['Q19'])
	q20=int(request.GET['Q20'])
	dpr=q1+q2+q3+q4+q5+q6+q7+q8+q9+q10+q11+q12+q13+q14+q15+q16+q17+q18+q19+q20
	print(dpr)
	depr=""
	if(dpr>=0 and dpr<=10):
		depr="Normal"
	elif(dpr>=11 and dpr<=16):
		depr="Mild Mood Disturbance"
	elif(dpr>=17 and dpr<=20):
		depr="Borderline Clinical Depression"
	elif(dpr>=21 and dpr<=30):
		depr="Moderate Depression"
	elif(dpr>=31 and dpr<=40):
		depr="Severe Depression"
	elif(dpr>=41):
		depr="Extreme Depression"

	dp=""
	s="select * from survey where empcode='%s' and month=%s"%(request.session['uid'],todaym)
	print(s)
	cur.execute(s)
	if(cur.rowcount>0):
		rs=cur.fetchall()
		for r in rs:
			dp=r[3]
			print("depr"+dp)
		if(dp == 'Nil'):
			print("if")
			cur.execute("update survey set depr='%s' where empcode='%s' and month=%s"%(depr,request.session['uid'],todaym))
			msg="<script>alert('Done');window.location='/emphome/';</script>"
			return HttpResponse(msg)
		else:
			msg="<script>alert('Already Attended this month');window.location='/emphome/';</script>"
			return HttpResponse(msg)

	else:
		cur.execute("insert into survey (empcode,attr,depr,sdate,month) values('%s','Nil','%s','%s','%s')"%(request.session['uid'],depr,today,todaym))
		return render (request,'emphome.html')
	# return HttpResponse(msg)





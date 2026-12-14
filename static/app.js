// since these are getters im setting them as const so they cant be edited
// seaching for each element using the object id
const dashboardEl = document.getElementById("dashboard-summary");
const studentListEl = document.getElementById("student-list");
const studentForm = document.getElementById("student-form");
const messageEl = document.getElementById("message");
const studentDetailEl = document.getElementById("student-detail");
const detailTitleEl = document.getElementById("detail-title");
const progressEl = document.getElementById("progress-summary");
const sessionForm = document.getElementById("session-form");
const sessionMessageEl = document.getElementById("session-message");
const sessionListEl = document.getElementById("session-list"); 

let selectedStudentId = null;


//making this asyncronouse to make sure there is no waiting time if the server takes time to respond keeping the app responsive during the wait
//fetching data from the fastAPI server
async function loadDashboard() {
    const response = await fetch("/dashboard");
    const data = await response.json();

    const avgText = data.overall_average_percentage === null
        ? "N/A"
        : `${data.overall_average_percentage}%`;

    dashboardEl.textContent =
        `Students: ${data.total_students} | ` +
        `Sessions: ${data.total_sessions} | ` +
        `Hours: ${data.total_hours} | ` +
        `Earnings: R${data.total_earnings.toFixed(2)} | ` +
        `Overall Avg: ${avgText}`;
}



//building HTML lists dynamically at runtime
async function loadStudents() {
    const response = await fetch("/students");
    const students = await response.json();

    studentListEl.innerHTML = ""; //clearing out the list because this will be called everytime i add or delete a student so this helps removing overflow

    //security measure if there is nothing in the list
    if (students.length === 0) {
        studentListEl.innerHTML = "<li>No students yet.</li>";
        return;
    }

    for (const student of students) {
        const li = document.createElement("li");
        li.textContent =
            `#${student.id} ${student.full_name} (${student.grade}, ${student.subject}, R${student.hourly_rate}/hr) `;

        const selectBtn = document.createElement("button");
        selectBtn.textContent = "Select";
        selectBtn.addEventListener("click", () => selectStudent(student.id));
        const deleteBtn = document.createElement("button");
        deleteBtn.textContent = "Delete";
        deleteBtn.addEventListener("click", () => deleteStudent(student.id));
        li.appendChild(selectBtn);
        li.appendChild(document.createTextNode(" "));
        li.appendChild(deleteBtn);
        studentListEl.appendChild(li);
    }
}



//sending a request to the database to delete a student using the student id
async function deleteStudent(studentId) {
    const response = await fetch(`/students/${studentId}`, {
        method: "DELETE",
    });

    if (!response.ok) {
        messageEl.textContent = `Delete failed (${response.status})`;
        return;
    }
    if (selectedStudentId === studentId){
        selectedStudentId = null;
        studentDetailEl.hidden = true
    }

    messageEl.textContent = `Deleted student #${studentId}`;
    await loadDashboard();
    await loadStudents();
}


//form submission and sending json
studentForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const payload = {
        full_name: document.getElementById("full_name").value,
        grade: document.getElementById("grade").value,
        subject: document.getElementById("subject").value,
        hourly_rate: Number(document.getElementById("hourly_rate").value),
        notes: document.getElementById("notes").value,
    };

    const response = await fetch("/students", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });

    if (!response.ok) {
        messageEl.textContent = `Error adding student (${response.status})`;
        return;
    }
    //once the student is saved this code is to empty out the form so that the input is cleard
    studentForm.reset();
    messageEl.textContent = "Student added!";
    await loadDashboard();
    await loadStudents();
});

async function selectStudent(studentId) {
    selectedStudentId = studentId;
    studentDetailEl.hidden = false;
    sessionMessageEl.textContent = "";

    await loadStudentProgress(studentId);
    await loadSessions(studentId);
}


async function loadStudentProgress(studentId) {
    const response = await fetch(`/students/${studentId}/progress`);
    const data = await response.json();

    detailTitleEl.textContent = `${data.full_name} (${data.subject})`;

    const avgText = data.average_percentage === null
        ? "N/A"
        : `${data.average_percentage}%`;

    progressEl.textContent =
        `Sessions: ${data.total_sessions} | ` +
        `Hours: ${data.total_hours} | ` +
        `Earnings: R${data.total_earnings.toFixed(2)} | ` +
        `Assessments: ${data.total_assessments} | ` +
        `Avg: ${avgText} | ` +
        `Trend: ${data.score_trend}`;
}


async function loadSessions(studentId) {
    const response = await fetch(`/students/${studentId}/sessions`);
    const sessions = await response.json();

    sessionListEl.innerHTML = "";

    if (sessions.length === 0) {
        sessionListEl.innerHTML = "<li>No sessions yet.</li>";
        return;
    }

    for (const session of sessions) {
        const li = document.createElement("li");
        li.textContent =
            `${session.session_date} - ${session.duration_hours} hrs - ${session.topic} (${session.notes || "no notes"}) `;

        const deleteBtn = document.createElement("button");
        deleteBtn.textContent = "Delete";
        deleteBtn.addEventListener("click", () => deleteSession(session.id));

        li.appendChild(deleteBtn);
        sessionListEl.appendChild(li);
    }
}


async function deleteSession(sessionId) { 
    const response = await fetch(`/sessions/${sessionId}`, {
        method: "DELETE",
    });

    if (!response.ok) {
        sessionMessageEl.textContent = `Delete failed (${response.status})`;
        return;
    }

    sessionMessageEl.textContent = `Deleted session #${sessionId}`;
    await loadDashboard();
    await loadStudentProgress(selectedStudentId);
    await loadSessions(selectedStudentId);
}



sessionForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (selectedStudentId === null) {
        return;
    }

    const payload = {
        session_date: document.getElementById("session_date").value,
        duration_hours: Number(document.getElementById("duration_hours").value),
        topic: document.getElementById("topic").value,
        notes: document.getElementById("session_notes").value,
    };

    const response = await fetch(`/students/${selectedStudentId}/sessions`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });

    if (!response.ok) {
        sessionMessageEl.textContent = `Error adding session (${response.status})`;
        return;
    }

    sessionForm.reset();
    sessionMessageEl.textContent = "Session added!";
    await loadDashboard();
    await loadStudentProgress(selectedStudentId);
    await loadSessions(selectedStudentId);
});


loadDashboard();
loadStudents();
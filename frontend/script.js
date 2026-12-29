
async function loadEmployees() {
    try {
        const response = await fetch("/api/employees");

        if (!response.ok) {
            throw new Error("Failed to load employees");
        }

        const employees = await response.json();

        const table = document.getElementById("employeeList");

        table.replaceChildren();

        employees.forEach(employee => {

            const row = document.createElement("tr");

            // Employee ID
            const idCell = document.createElement("td");
            idCell.textContent = employee.id;
            row.appendChild(idCell);

            // Profile image
            const imageCell = document.createElement("td");

            if (employee.profile_image) {
                const img = document.createElement("img");

                img.src = "/api/uploads/" +
                    encodeURIComponent(employee.profile_image);

                img.alt = employee.name + " profile";
                img.width = 60;
                img.height = 60;
                img.style.objectFit = "cover";
                img.style.borderRadius = "50%";

                imageCell.appendChild(img);
            } else {
                imageCell.textContent = "No image";
            }

            row.appendChild(imageCell);

            // Remaining employee details
            const fields = [
                employee.name,
                employee.email,
                employee.department,
                employee.designation
            ];

            fields.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value ?? "";
                row.appendChild(cell);
            });

            table.appendChild(row);
        });

    } catch (error) {
        console.error("Error loading employees:", error);
    }
}


document.getElementById("employeeForm")
.addEventListener("submit", async function(event) {

    event.preventDefault();

    const formData = new FormData();

    formData.append(
        "name",
        document.getElementById("name").value
    );

    formData.append(
        "email",
        document.getElementById("email").value
    );

    formData.append(
        "department",
        document.getElementById("department").value
    );

    formData.append(
        "designation",
        document.getElementById("designation").value
    );

    const image = document.getElementById("profile_image").files[0];

    if (image) {
        formData.append("profile_image", image);
    }

    try {
        const response = await fetch("/api/employees", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (response.ok) {

            alert("Employee added successfully!");

            this.reset();

            await loadEmployees();

        } else {
            alert(result.error || "Failed to add employee");
        }

    } catch (error) {
        console.error("Error adding employee:", error);
        alert("Unable to connect to backend");
    }

});


loadEmployees();


from flask import Flask, jsonify, request, send_from_directory
import pymysql
import os
import uuid
from werkzeug.utils import secure_filename

app = Flask(__name__)

# EFS-mounted upload directory
UPLOAD_FOLDER = "/app/uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def get_db_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "db"),
        user=os.getenv("DB_USER", "employee_user"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "employee_db"),
        cursorclass=pymysql.cursors.DictCursor
    )


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/employees", methods=["GET"])
def get_employees():
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM employees")
            employees = cursor.fetchall()

        return jsonify(employees), 200

    finally:
        connection.close()


@app.route("/employees", methods=["POST"])
def add_employee():

    # Support both JSON and multipart form submissions
    if request.is_json:
        data = request.get_json()
        image = None
    else:
        data = request.form
        image = request.files.get("profile_image")

    required_fields = ["name", "email", "department", "designation"]

    for field in required_fields:
        if not data.get(field):
            return jsonify({"error": f"{field} is required"}), 400

    image_filename = None

    if image and image.filename:
        if not allowed_file(image.filename):
            return jsonify({"error": "Unsupported image format"}), 400

        original_name = secure_filename(image.filename)
        extension = original_name.rsplit(".", 1)[1].lower()

        image_filename = f"{uuid.uuid4().hex}.{extension}"

        image.save(
            os.path.join(UPLOAD_FOLDER, image_filename)
        )

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            sql = """
                INSERT INTO employees
                (name, email, department, designation, profile_image)
                VALUES (%s, %s, %s, %s, %s)
            """

            cursor.execute(sql, (
                data["name"],
                data["email"],
                data["department"],
                data["designation"],
                image_filename
            ))

        connection.commit()

        return jsonify({
            "message": "Employee added successfully",
            "profile_image": image_filename
        }), 201

    except Exception:
        connection.rollback()

        # Remove uploaded file if database insertion fails
        if image_filename:
            image_path = os.path.join(UPLOAD_FOLDER, image_filename)
            if os.path.exists(image_path):
                os.remove(image_path)

        raise

    finally:
        connection.close()


@app.route("/uploads/<filename>", methods=["GET"])
def get_uploaded_image(filename):
    return send_from_directory(
        UPLOAD_FOLDER,
        filename
    )


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({"error": "Image must be 5 MB or smaller"}), 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

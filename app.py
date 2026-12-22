


from flask import Flask, render_template, jsonify
from datetime import datetime

app = Flask(__name__)

# Application version details
current_version = "Version 1"
previous_version = None

# Deployment and recovery status
deployment_status = "Waiting for deployment"
recovery_status = "Not required"

deployment_history = []


# Check application health
def check_application_health():
    return {
        "status": "Healthy",
        "message": "Application is running successfully",
        "checked_at": datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    }


# Home page
@app.route("/")
def home():
    health = check_application_health()
    return render_template("index.html", health=health)


# Health check API
@app.route("/health")
def health_check():
    return jsonify(check_application_health())


# Application status API
@app.route("/api/status")
def application_status():
    return jsonify({
        "application": "AutoRecover",
        "status": "Running",
        "current_version": current_version,
        "deployment": deployment_status,
        "recovery": recovery_status,
        "history": deployment_history
    })


# STEP 6: Successful deployment simulation
@app.route("/deploy", methods=["POST"])
def deploy():
    global current_version, previous_version
    global deployment_status, recovery_status

    previous_version = current_version
    current_version = "Version 2"

    deployment_status = "Successful"
    recovery_status = "Not required"

    deployment_history.append({
        "version": current_version,
        "status": deployment_status
    })

    return jsonify({
        "message": "Deployment completed successfully",
        "current_version": current_version,
        "deployment_status": deployment_status
    })


# STEP 7 and 9: Failed deployment and automatic recovery
@app.route("/deploy/fail", methods=["POST"])
def failed_deployment():
    global current_version, previous_version
    global deployment_status, recovery_status

    deployment_status = "Failed"

    deployment_history.append({
        "version": current_version,
        "status": "Failed"
    })

    # STEP 9: Automatically recover previous version
    if previous_version is not None:

        current_version = previous_version
        deployment_status = "Rolled Back"
        recovery_status = "Completed"

        deployment_history.append({
            "version": current_version,
            "status": "Recovered"
        })

        return jsonify({
            "message": "Deployment failed. Automatic recovery successful.",
            "current_version": current_version,
            "deployment_status": deployment_status,
            "recovery_status": recovery_status
        })

    recovery_status = "Failed"

    return jsonify({
        "message": "Deployment failed. No previous version available.",
        "current_version": current_version,
        "recovery_status": recovery_status
    }), 400


# STEP 8: Manual recovery API (kept for separate testing)
@app.route("/recover", methods=["POST"])
def recover():
    global current_version, deployment_status, recovery_status

    if previous_version is not None:
        current_version = previous_version
        deployment_status = "Rolled Back"
        recovery_status = "Completed"

        deployment_history.append({
            "version": current_version,
            "status": "Recovered"
        })

        return jsonify({
            "message": "Recovery successful",
            "current_version": current_version,
            "recovery_status": recovery_status
        })

    return jsonify({
        "message": "No previous version available for recovery",
        "recovery_status": "Failed"
    }), 400


# Run application
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

pipeline {
    agent {
        label 'fa23-bse-054-linux'
    }

    triggers {
        pollSCM('* * * * *')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    env.GIT_COMMIT_SHA = sh(script: 'git rev-parse HEAD', returnStdout: true).trim()
                }
                echo "Checked out Git commit: ${env.GIT_COMMIT_SHA}"
            }
        }

        stage('Environment Check') {
            steps {
                echo "Job Name: ${env.JOB_NAME}"
                echo "Build Number: ${env.BUILD_NUMBER}"
                echo "Agent Name: ${env.NODE_NAME}"
                sh 'python3 --version'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '''
                        . venv/bin/activate
                        pytest -v --junitxml=report.xml
                    '''
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '''
                    . venv/bin/activate
                    python3 - << 'EOF'
import json
import os
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

tree = ET.parse("report.xml")
root = tree.getroot()
suites = [root] if root.tag == "testsuite" else root.findall("testsuite")

total = 0
failures = 0
errors = 0
test_cases = []

for suite in suites:
    total += int(suite.attrib.get("tests", 0))
    failures += int(suite.attrib.get("failures", 0))
    errors += int(suite.attrib.get("errors", 0))
    for tc in suite.findall("testcase"):
        fail_node = tc.find("failure")
        err_node = tc.find("error")
        if fail_node is not None:
            outcome = "failed"
            message = fail_node.attrib.get("message", "")
        elif err_node is not None:
            outcome = "failed"
            message = err_node.attrib.get("message", "")
        else:
            outcome = "passed"
            message = ""
        test_cases.append({
            "name": tc.attrib.get("name", ""),
            "classname": tc.attrib.get("classname", ""),
            "status": outcome,
            "message": message
        })

failed_count = failures + errors
passed_count = max(0, total - failed_count)
overall_status = "PASSED" if failed_count == 0 and total > 0 else "FAILED"

report = {
    "student_id": "fa23-bse-054",
    "job_name": os.environ.get("JOB_NAME", ""),
    "build_number": os.environ.get("BUILD_NUMBER", ""),
    "agent_name": os.environ.get("NODE_NAME", ""),
    "commit_sha": os.environ.get("GIT_COMMIT_SHA", ""),
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "summary": {
        "status": overall_status,
        "total": total,
        "passed": passed_count,
        "failed": failed_count
    },
    "tests": test_cases
}

with open("test-report.json", "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print(json.dumps(report, indent=2))
EOF
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'test-report.json, report.xml', allowEmptyArchive: false, fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                sh '''
                    curl -f -X POST http://host.docker.internal:5001/report \
                      -H "Content-Type: application/json" \
                      -d @test-report.json
                '''
            }
        }
    }
}
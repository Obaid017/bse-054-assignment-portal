pipeline {
    agent {
        label 'fa23-bse-054-linux'
    }

    environment {
        IMAGE_NAME = 'assignment-portal'
        DOCKER_TEST_CONTAINER = "portal-docker-test-${env.BUILD_NUMBER}"
        COMPOSE_TEST_CONTAINER = "portal-compose-test-${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    def shortSha = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                    env.IMAGE_TAG = "${env.BUILD_NUMBER}-${shortSha}"
                }
                sh 'rm -rf test-results && mkdir -p test-results'
            }
        }

        stage('Docker Check') {
            steps {
                sh 'docker version'
                sh 'docker compose version'
            }
        }

        stage('Build') {
            steps {
                sh 'docker build -t "${IMAGE_NAME}:${IMAGE_TAG}" .'
            }
        }

        stage('Test with Docker') {
            steps {
                sh '''
                    docker rm -f "${DOCKER_TEST_CONTAINER}" >/dev/null 2>&1 || true
                    set +e
                    docker run --name "${DOCKER_TEST_CONTAINER}" "${IMAGE_NAME}:${IMAGE_TAG}" \
                        pytest -v --junitxml=/tmp/docker-junit.xml
                    TEST_EXIT=$?
                    set -e
                    docker cp "${DOCKER_TEST_CONTAINER}:/tmp/docker-junit.xml" test-results/docker-junit.xml || true
                    docker rm -f "${DOCKER_TEST_CONTAINER}" >/dev/null 2>&1 || true
                    exit $TEST_EXIT
                '''
            }
        }

        stage('Test with Compose') {
            steps {
                sh '''
                    docker rm -f "${COMPOSE_TEST_CONTAINER}" >/dev/null 2>&1 || true
                    set +e
                    docker compose --profile test run --name "${COMPOSE_TEST_CONTAINER}" tests
                    TEST_EXIT=$?
                    set -e
                    docker cp "${COMPOSE_TEST_CONTAINER}:/results/compose-junit.xml" test-results/compose-junit.xml || true
                    docker rm -f "${COMPOSE_TEST_CONTAINER}" >/dev/null 2>&1 || true
                    exit $TEST_EXIT
                '''
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_PASS'
                )]) {
                    sh '''
                        set -e
                        trap 'docker logout >/dev/null 2>&1 || true' EXIT
                        echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
                        docker tag "${IMAGE_NAME}:${IMAGE_TAG}" "${DOCKER_USER}/${IMAGE_NAME}:${IMAGE_TAG}"
                        docker tag "${IMAGE_NAME}:${IMAGE_TAG}" "${DOCKER_USER}/${IMAGE_NAME}:latest"
                        docker push "${DOCKER_USER}/${IMAGE_NAME}:${IMAGE_TAG}"
                        docker push "${DOCKER_USER}/${IMAGE_NAME}:latest"
                    '''
                }
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    set -e
                    docker compose up -d --no-build --wait --wait-timeout 60 portal
                    CONTAINER_ID=$(docker compose ps -q portal)
                    STATUS=$(docker inspect --format='{{.State.Health.Status}}' "${CONTAINER_ID}")
                    echo "Portal container health status: ${STATUS}"
                    test "${STATUS}" = "healthy"
                    docker compose exec -T portal python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=2).read().decode())"
                    docker compose ps
                '''
            }
        }
    }

    post {
        always {
            sh '''
                docker rm -f "${DOCKER_TEST_CONTAINER}" "${COMPOSE_TEST_CONTAINER}" >/dev/null 2>&1 || true
            '''
            junit allowEmptyResults: true, testResults: 'test-results/*.xml'
        }
    }
}
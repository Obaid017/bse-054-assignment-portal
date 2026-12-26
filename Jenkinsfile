pipeline {
    agent {
        label 'fa23-bse-054-linux'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Docker Check') {
            steps {
                sh 'docker version'
                sh 'docker compose version'
            }
        }
    }
}
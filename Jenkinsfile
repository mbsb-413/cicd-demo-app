pipeline {
    agent any

    parameters {
        string(name: 'REPO_URL', defaultValue: 'https://github.com/mbsb-413/cicd-demo-app.git')
        string(name: 'GIT_BRANCH', defaultValue: 'master')
        booleanParam(name: 'RUN_TESTS', defaultValue: true)
        booleanParam(name: 'DEPLOY', defaultValue: false)
        string(name: 'APP_PORT', defaultValue: '18080')
    }

    stages {
        stage('Validate') {
            steps {
                deleteDir()

                script {
                    if (!params.REPO_URL.trim() || !params.GIT_BRANCH.trim()) {
                        error('REPO_URL и GIT_BRANCH не должны быть пустыми')
                    }

                    if (!params.APP_PORT.trim().isInteger()) {
                        error('APP_PORT должен быть целым числом')
                    }

                    def port = params.APP_PORT.trim().toInteger()

                    if (port < 1024 || port > 65535) {
                        error('APP_PORT должен быть от 1024 до 65535')
                    }

                    env.APP_PORT = port.toString()

                    if (params.DEPLOY && !params.RUN_TESTS) {
                        error('Для DEPLOY=true необходимо включить RUN_TESTS')
                    }
                }
            }
        }

        stage('Checkout') {
            steps {
                git url: params.REPO_URL.trim(),
                    branch: params.GIT_BRANCH.trim()

                script {
                    env.COMMIT_SHA = sh(
                        script: 'git rev-parse HEAD',
                        returnStdout: true
                    ).trim()
                }

                echo "Branch: ${params.GIT_BRANCH}"
                echo "Commit SHA: ${env.COMMIT_SHA}"
                echo "BUILD_NUMBER: ${env.BUILD_NUMBER}"
            }
        }

        stage('Validate files') {
            steps {
                sh '''
                    test -f README.md
                    test -f requirements.txt
                    test -f Jenkinsfile
                    test -f Dockerfile
                    test -f .dockerignore
                    test -f src/calculator.py
                    test -f src/app.py
                    test -f tests/test_app.py
                    test -f ansible/deploy.yml
                    test -d src
                    test -d tests
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install -r requirements.txt
                    .venv/bin/flake8 src tests
                '''
            }
        }

        stage('Test') {
            when {
                expression { params.RUN_TESTS }
            }
            steps {
                sh '.venv/bin/coverage run -m unittest discover -s tests -v'
            }
        }

        stage('Build Image') {
            steps {
                script {
                    env.IMAGE_NAME = "student-app:${env.BUILD_NUMBER}-${env.COMMIT_SHA.substring(0, 7)}"
                }

                sh 'docker build -t "$IMAGE_NAME" .'
            }
        }

        stage('Deploy') {
            when {
                expression { params.DEPLOY }
            }
            steps {
                sh '''
                    ansible-playbook ansible/deploy.yml \
                        -e "image_name=$IMAGE_NAME app_port=$APP_PORT"
                '''
            }
        }

        stage('Verify') {
            when {
                expression { params.DEPLOY }
            }
            steps {
                sh 'curl --fail http://127.0.0.1:$APP_PORT/health'
            }
        }
    }

    post {
        always {
            writeFile file: 'build-info.txt', text: """BUILD_NUMBER=${env.BUILD_NUMBER}
GIT_BRANCH=${params.GIT_BRANCH}
COMMIT_SHA=${env.COMMIT_SHA ?: 'unknown'}
IMAGE_NAME=${env.IMAGE_NAME ?: 'unknown'}
"""

            script {
                if (fileExists('.coverage')) {
                    sh '.venv/bin/coverage xml -o coverage.xml'
                }
            }

            archiveArtifacts artifacts: 'build-info.txt,coverage.xml'
            echo "Результат Pipeline: ${currentBuild.currentResult}"
        }
    }
}

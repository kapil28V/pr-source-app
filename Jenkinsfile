
pipeline {
    agent any

    stages {
        stage('Checkout Source Code') {
            steps {
                echo 'Source application checked out by Jenkins'
            }
        }

        stage('Download Evaluation Script') {
            steps {
                sh '''
                    rm -rf evaluation-script

                    git clone --depth 1 https://github.com/kapil28V/pr-evaluation-script.git evaluation-script
                '''
            }
        }

        stage('Evaluate Application') {
            steps {
                sh '''
                    python3 evaluation-script/evaluate.py "$WORKSPACE"
                '''
            }
        }
    }
}

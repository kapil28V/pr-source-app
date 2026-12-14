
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
                script {
                    def report = sh(
                        script: 'python3 evaluation-script/evaluate.py "$WORKSPACE"',
                        returnStdout: true
                    ).trim()

                    echo report

                    def scoreMatcher = (report =~ /FINAL SCORE: (\\d+)\\/100/)

                    if (!scoreMatcher.find()) {
                        error('Could not find evaluation score')
                    }

                    env.EVALUATION_SCORE = scoreMatcher.group(1)

                    echo "Captured Evaluation Score: ${env.EVALUATION_SCORE}"
                }
            }
        }

        stage('Decide Pull Request Outcome') {
            steps {
                script {
                    if (env.EVALUATION_SCORE.toInteger() > 75) {
                        echo 'APPROVED: Score is greater than 75.'
                        echo 'Next action: Automatically merge Pull Request.'
                    } else {
                        echo 'REJECTED: Score is 75 or below.'
                        echo 'Next action: Automatically close Pull Request.'
                    }
                }
            }
        }
    }
}


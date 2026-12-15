pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    environment {
        APP_URL = 'http://127.0.0.1:5000'
    }

    stages {

        stage('Checkout Feature Branch Code') {
            steps {
                echo 'Application source code checked out'
                sh 'git log -1 --oneline'
                echo "Branch: ${env.BRANCH_NAME}"
                echo "PR Source: ${env.CHANGE_BRANCH}"
            }
        }

        stage('Download Evaluation Script') {
            steps {
                sh '''
                    rm -rf evaluation-script
                    git clone --depth 1 \
                    https://github.com/kapil28V/pr-evaluation-script.git \
                    evaluation-script
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .jenkins-venv
                    .jenkins-venv/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Start Flask Application') {
            steps {
                sh '''
                    if curl -s --max-time 2 "$APP_URL" > /dev/null; then
                        echo "Port 5000 is already in use"
                        exit 1
                    fi

                    nohup .jenkins-venv/bin/python app.py \
                    > app.log 2>&1 < /dev/null &

                    echo $! > app.pid
                '''

                sh '''
                    for attempt in $(seq 1 20); do
                        if curl -s --max-time 2 "$APP_URL" > /dev/null; then
                            echo "Flask application is running"
                            exit 0
                        fi

                        sleep 1
                    done

                    cat app.log
                    exit 1
                '''
            }
        }

        stage('Live Application Testing') {
            steps {
                script {
                    def report = sh(
                        script: 'python3 evaluation-script/evaluate_live.py "$APP_URL"',
                        returnStdout: true
                    ).trim()

                    echo report

                    def matcher = (
                        report =~ /FINAL SCORE: (\d+)\/100/
                    )

                    if (!matcher.find()) {
                        error('Evaluation score not found')
                    }

                    env.EVALUATION_SCORE = matcher.group(1)

                    echo "Live Evaluation Score: ${env.EVALUATION_SCORE}"
                }
            }
        }

        stage('Merge or Close Pull Request') {
            when {
                changeRequest target: 'dev'
            }

            steps {
                script {
                    withCredentials([usernamePassword(
                        credentialsId: 'github-pr-username-token',
                        usernameVariable: 'GITHUB_USER',
                        passwordVariable: 'GITHUB_TOKEN'
                    )]) {

                        if (env.EVALUATION_SCORE.toInteger() > 75) {

                            sh '''
                                curl --fail-with-body -sS \
                                -X PUT \
                                -H "Accept: application/vnd.github+json" \
                                -H "Authorization: Bearer $GITHUB_TOKEN" \
                                https://api.github.com/repos/kapil28V/pr-source-app/pulls/$CHANGE_ID/merge \
                                -d '{"merge_method":"merge"}'
                            '''

                            echo 'Pull Request merged successfully.'

                        } else {

                            sh '''
                                curl --fail-with-body -sS \
                                -X PATCH \
                                -H "Accept: application/vnd.github+json" \
                                -H "Authorization: Bearer $GITHUB_TOKEN" \
                                https://api.github.com/repos/kapil28V/pr-source-app/pulls/$CHANGE_ID \
                                -d '{"state":"closed"}'
                            '''

                            echo 'Pull Request rejected and closed.'
                        }
                    }
                }
            }
        }
    }

    post {
        always {
            sh '''
                if [ -f app.pid ]; then
                    kill "$(cat app.pid)" 2>/dev/null || true
                    rm -f app.pid
                fi

                echo "Application cleanup completed"
            '''

            archiveArtifacts(
                artifacts: 'app.log',
                allowEmptyArchive: true
            )
        }
    }
}

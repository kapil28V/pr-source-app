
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

                    def scoreMatcher = (report =~ /FINAL SCORE: (\d+)\/100/)

                    if (!scoreMatcher.find()) {
                        error('Could not find evaluation score')
                    }

                    env.EVALUATION_SCORE = scoreMatcher.group(1)

                    echo "Captured Evaluation Score: ${env.EVALUATION_SCORE}"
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
                                  -H "X-GitHub-Api-Version: 2022-11-28" \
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
                                  -H "X-GitHub-Api-Version: 2022-11-28" \
                                  https://api.github.com/repos/kapil28V/pr-source-app/pulls/$CHANGE_ID \
                                  -d '{"state":"closed"}'
                            '''

                            echo 'Pull Request closed because score is 75 or below.'
                        }
                    }
                }
            }
        }
    }
}

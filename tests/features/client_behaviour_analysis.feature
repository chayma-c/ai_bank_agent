Feature: Client Behaviour Analysis
  As a bank agent
  I want to analyze client transaction behaviour
  So that I can detect suspicious activities such as fraud, money laundering, or social engineering

  Background:
    Given the banking AI agent system is running
    And the transaction database Excel file is available

  # ─────────────────────────────────────────────
  # Happy path
  # ─────────────────────────────────────────────
  Scenario: Successful inquiry with clean client behaviour
    Given the user is on the chatbot page
    When the user enters a valid prompt "Analyze the behaviour of account ACC001"
    And provides valid account credentials for "ACC001"
    Then the agent retrieves transactions for account "ACC001"
    And the agent analyses the transaction patterns
    And the agent responds with a clean behaviour report
    And a report Excel document is generated at "reports/ACC001_report.xlsx"

  Scenario: Detection of money laundering pattern
    Given the user is on the chatbot page
    When the user enters a valid prompt "Analyze the behaviour of account ACC_ML001"
    And provides valid account credentials for "ACC_ML001"
    Then the agent retrieves transactions for account "ACC_ML001"
    And the agent detects regular large deposits with vague income sources
    And the agent flags the account as "SUSPICIOUS - MONEY LAUNDERING"
    And the report includes a detailed explanation of the pattern
    And a report Excel document is generated at "reports/ACC_ML001_report.xlsx"

  Scenario: Detection of social engineering victim pattern
    Given the user is on the chatbot page
    When the user enters a valid prompt "Analyze the behaviour of account ACC_SE001"
    And provides valid account credentials for "ACC_SE001"
    Then the agent retrieves transactions for account "ACC_SE001"
    And the agent detects a new admin added followed by a large transfer to an unknown IBAN
    And the agent flags the account as "SUSPICIOUS - SOCIAL ENGINEERING VICTIM"
    And the report includes a detailed explanation of the pattern
    And a report Excel document is generated at "reports/ACC_SE001_report.xlsx"

  # ─────────────────────────────────────────────
  # Error / edge cases
  # ─────────────────────────────────────────────
  Scenario: Invalid account number provided
    Given the user is on the chatbot page
    When the user enters a valid prompt "Analyze the behaviour of account INVALID999"
    And provides credentials for account "INVALID999"
    Then the agent returns an error message "Account not found"
    And no report is generated

  Scenario: Empty transaction history
    Given the user is on the chatbot page
    When the user enters a valid prompt "Analyze the behaviour of account ACC_EMPTY"
    And provides valid account credentials for "ACC_EMPTY"
    Then the agent retrieves no transactions for account "ACC_EMPTY"
    And the agent responds with "No transactions found for the specified account"

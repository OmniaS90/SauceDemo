Feature: TC-001 End-to-End Order Processing
  Each scenario is one Prefect task. They run in order and share one browser.
  The "# Step" comments are the step numbers from the TC-001 document.

  @login
  Scenario: Login
    # Step 1
    Given I open the SauceDemo website
    Then the Login page is displayed
    # Step 2
    When I enter a valid username and password
    Then the credentials are entered
    # Step 3
    When I click Login
    Then the Products page is displayed

  @place_order
  Scenario: Place Order
    # Step 4
    When I select "Sauce Labs Backpack"
    Then the details of "Sauce Labs Backpack" are displayed
    And I extract the price of "Sauce Labs Backpack"
    # Step 5
    When I add the product to the cart
    Then the cart contains 1 product
    # Step 6
    When I return to the products list
    Then the Products page is displayed
    # Step 7
    When I select "Sauce Labs Bike Light"
    Then the details of "Sauce Labs Bike Light" are displayed
    And I extract the price of "Sauce Labs Bike Light"
    # Step 8
    When I add the product to the cart
    Then the cart contains 2 products
    And assert the extracted price of "Sauce Labs Backpack" is $29.99
    And assert the extracted price of "Sauce Labs Bike Light" is $9.99
    # Step 9
    When I open the shopping cart
    Then the Cart page is displayed
    And the cart lists the products I selected
    # Step 10
    When I click Checkout
    Then the Checkout Information page is displayed
    # Step 11
    When I enter my first name
    # Step 12
    And I enter my last name
    # Step 13
    And I enter my postal code
    # Step 14
    And I click Continue
    Then the Order Overview page is displayed
    And the order total is correct
    # Step 15
    When I click Finish
    Then the Order Confirmation page is displayed

  @download_pdf
  Scenario: Download PDF
    # Step 16
    When I click Generate PDF order
    # Step 17
    Then the PDF is downloaded
    # Step 18
    When I save the PDF to the downloads folder
    Then the PDF matches my order

  @send_email
  Scenario: Send Email
    # Step 19
    When I compose an email to the recipient
    # Step 20
    And I attach the downloaded PDF
    # Step 21
    And I send the email
    Then the mail server accepts the email

  @logout
  Scenario: Logout
    # Step 22
    When I return to the application
    Then the Order Confirmation page is displayed
    # Step 23
    When I click Back Home
    Then the Products page is displayed
    # Step 24
    When I open the menu
    Then the menu is displayed
    # Step 25
    When I click Logout
    Then the Login page is displayed
    # Step 26
    When I close the browser
    Then the browser session is ended

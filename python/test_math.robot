*** Settings ***
Library     math_keywords.py

*** Test Cases ***
addition Test
    ${result} =     Add     3    4    
    should be equal as numbers    ${result}   7

subtraction Test
    ${result} =  Sub    7    4
    Should Be Equal As Numbers    ${result}   3

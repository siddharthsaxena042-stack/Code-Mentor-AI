"""
Pre-loaded code snippets for demonstration and testing in CodeMentor AI.
Includes buggy, vulnerable, complex, and clean code across multiple programming languages.
"""

SAMPLE_SNIPPETS = {
    "Python: Buggy & Insecure (High Risk Demo)": {
        "language": "Python",
        "description": "Contains hardcoded API keys, SQL injection, eval() security flaw, high complexity, bare except, and missing docs.",
        "code": '''import os
import sqlite3
from math import *

# Insecure API Key exposure
API_KEY = "sk-demo-exposed-secret-key-981273918237912837192837"
DB_PASS = "admin_password_123"

global_counter = 0

def process_user_data(user_id, input_payload, db_path):
    global global_counter
    global_counter += 1
    
    # Security Risk: eval arbitrary execution
    parsed_meta = eval(input_payload)
    
    # Security Risk: SQL Injection
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    query = "SELECT * FROM users WHERE id = '" + str(user_id) + "'"
    cursor.execute(query)
    results = cursor.fetchall()
    
    # Extreme Cyclomatic Complexity (Deep nesting & redundant branches)
    data_list = []
    for row in results:
        if row[1] is not None:
            if len(row[1]) > 5:
                if row[2] == True:
                    for item in row[3:]:
                        if item > 10:
                            if item < 100:
                                data_list.append(item * 2)
                            else:
                                data_list.append(item)
                        elif item == 0:
                            data_list.append(-1)
                        else:
                            data_list.append(0)
                else:
                    if row[2] == False:
                        data_list.append(999)
            elif len(row[1]) == 0:
                data_list.append(0)
                
    # Anti-Pattern: Bare except swallowing errors
    try:
        f = open("log.txt", "w")
        f.write(str(data_list))
    except:
        pass
        
    print("Debug: Processed user data successfully") # Debug print left behind
    return data_list
''',
    },

    "JavaScript: Insecure & Leaky DOM (Web Demo)": {
        "language": "JavaScript",
        "description": "Features innerHTML XSS injection, hardcoded JWT token, unhandled async rejection, and memory leak.",
        "code": '''// CodeMentor AI Demo - Insecure Web Script
const AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c";

function renderUserProfile(containerId, userData) {
    // Security Flaw: Direct innerHTML assignment prone to XSS
    const container = document.getElementById(containerId);
    container.innerHTML = "<div><h3>User: " + userData.name + "</h3><p>" + userData.bio + "</p></div>";
    
    // Memory Leak: Uncleaned interval
    setInterval(function() {
        console.log("Polling telemetry for: " + userData.name);
    }, 1000);
}

async function fetchUserOrders(userId) {
    // Unsafe HTTP endpoint and unhandled Promise rejection
    const response = await fetch("http://api.internal-commerce.com/orders?id=" + userId, {
        headers: { "Authorization": "Bearer " + AUTH_TOKEN }
    });
    
    // Anti-Pattern: Loose boolean check & redundant condition
    if (response.ok === true) {
        const json = await response.json();
        return json;
    }
}
''',
    },

    "Java: SQL Injection & Resource Leak (Enterprise Demo)": {
        "language": "Java",
        "description": "Demonstrates SQL injection, unclosed I/O streams, and empty catch blocks in Java.",
        "code": '''package com.codementor.demo;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.Statement;
import java.io.FileInputStream;

public class OrderManager {
    private static final String DB_URL = "mysql://root:supersecret123@localhost:3306/shop_db";

    public void exportOrderReport(String customerId, String filePath) {
        try {
            // Security Flaw: SQL Injection via string concatenation
            Connection conn = DriverManager.getConnection(DB_URL);
            Statement stmt = conn.createStatement();
            String query = "SELECT * FROM orders WHERE customer_id = '" + customerId + "'";
            ResultSet rs = stmt.executeQuery(query);

            // Resource Leak: FileInputStream not closed in try-with-resources
            FileInputStream fis = new FileInputStream(filePath);
            int data = fis.read();
            
            while (rs.next()) {
                System.out.println("Order ID: " + rs.getString("id"));
            }
        } catch (Exception e) {
            // Anti-Pattern: Silent exception swallow
        }
    }
}
''',
    },

    "C++: Buffer Overflow & Memory Leak (Systems Demo)": {
        "language": "C++",
        "description": "Unsafe strcpy buffer overflow, missing delete memory leak, and naked pointers.",
        "code": '''#include <iostream>
#include <cstring>

void copyUserData(const char* userInput) {
    // Security Flaw: Unbounded buffer prone to stack buffer overflow
    char localBuffer[32];
    strcpy(localBuffer, userInput); 
    
    // Memory Leak: Heap allocation without corresponding delete
    int* numbers = new int[100];
    for (int i = 0; i < 100; ++i) {
        numbers[i] = i * 2;
    }
    
    std::cout << "Buffer Content: " << localBuffer << std::endl;
}

int main() {
    char maliciousInput[] = "This is an extremely long string that exceeds 32 characters easily!";
    copyUserData(maliciousInput);
    return 0;
}
''',
    },

    "Python: Clean & Production-Ready (A+ Grade Demo)": {
        "language": "Python",
        "description": "Exemplary code with docstrings, type annotations, binary search O(log N) algorithm, and error handling.",
        "code": '''"""
High-Performance Binary Search Module.
Provides deterministic, logarithmic search utilities with type safety.
"""

from typing import List, TypeVar, Optional

T = TypeVar("T")


def binary_search(elements: List[T], target: T) -> Optional[int]:
    """
    Performs a binary search on a sorted list to locate the index of the target item.

    Args:
        elements: A pre-sorted list of comparable items.
        target: The item to search for.

    Returns:
        The 0-based integer index of target if found, otherwise None.

    Complexity:
        Time: O(log N)
        Space: O(1)
    """
    if not elements:
        return None

    low: int = 0
    high: int = len(elements) - 1

    while low <= high:
        mid: int = low + (high - low) // 2
        mid_val: T = elements[mid]

        if mid_val == target:
            return mid
        elif mid_val < target:
            low = mid + 1
        else:
            high = mid - 1

    return None
''',
    },
}

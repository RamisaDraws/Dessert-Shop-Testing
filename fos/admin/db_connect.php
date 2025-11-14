<?php 

// Database connection for cross-platform compatibility
// - Windows (MariaDB): runneradmin @ 127.0.0.1
// - Ubuntu (MySQL container): root @ 127.0.0.1
// - Local XAMPP: root @ localhost

// Try Windows MariaDB setup first (runneradmin @ 127.0.0.1)
try {
    $conn = new mysqli('127.0.0.1', 'runneradmin', '', 'fos_db');
} catch (mysqli_sql_exception $e) {
    // If that fails, try Ubuntu MySQL container setup (root @ 127.0.0.1)
    try {
        $conn = new mysqli('127.0.0.1', 'root', '', 'fos_db');
    } catch (mysqli_sql_exception $e) {
        // If that also fails, try local XAMPP setup (root @ localhost)
        try {
            $conn = new mysqli('localhost', 'root', '', 'fos_db');
        } catch (mysqli_sql_exception $e) {
            // If all attempts fail, show error and exit
            die("Could not connect to MySQL. Tried:<br>" .
                "1. MariaDB (runneradmin @ 127.0.0.1)<br>" .
                "2. MySQL Container (root @ 127.0.0.1)<br>" .
                "3. Local XAMPP (root @ localhost)<br>" .
                "Last error: " . $e->getMessage());
        }
    }
}
<?php 

// Use 127.0.0.1 for GitHub Actions, localhost for local XAMPP
// GitHub Actions sets GITHUB_ACTIONS environment variable
$db_host = getenv('GITHUB_ACTIONS') === 'true' ? '127.0.0.1' : 'localhost';

$conn = new mysqli($db_host, 'root', '', 'fos_db') or die("Could not connect to mysql: " . mysqli_connect_error());
<?php
// A simple page vulnerable to Local File Inclusion - supports both GET and POST
$file = '';
if (isset($_POST['page'])) {
    $file = $_POST['page'];
} elseif (isset($_GET['page'])) {
    $file = $_GET['page'];
}

echo "<h1>Welcome to the Vulnerable App</h1>";
echo "<p>Viewing page: " . htmlspecialchars($file) . "</p>";

// The vulnerability: including user input without validation
if(isset($file) && $file != '') {
    include($file);
}
?>

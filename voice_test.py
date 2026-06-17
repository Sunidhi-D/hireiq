import streamlit as st
import streamlit.components.v1 as components

components.html("""
    <button onclick="testClick()">Test Button</button>
    <p id="result">Not clicked yet</p>
    <script>
    function testClick() {
        document.getElementById('result').innerText = 'Button works!';
    }
    </script>
""", height=100)
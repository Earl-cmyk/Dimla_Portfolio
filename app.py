import os
import json
import sqlite3
from datetime import datetime
from pathlib import Path

from flask import Flask, request, jsonify, render_template_string, g, send_from_directory, abort
from flask_cors import CORS
from email_validator import validate_email, EmailNotValidError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'portfolio-secret-key-2023')
app.config['DATABASE'] = 'portfolio.db'

# ========== HTML TEMPLATE ==========
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Earl Jhon D. Dimla - Portfolio</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&family=Montserrat:wght@400;600;700&display=swap" rel="stylesheet">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        :root {
            --primary-color: #3a86ff;
            --secondary-color: #8338ec;
            --accent-color: #ff006e;
            --dark-color: #1a1a2e;
            --light-color: #f8f9fa;
            --gray-color: #6c757d;
            --success-color: #06d6a0;
            --shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
            --transition: all 0.3s ease;
        }
        html { scroll-behavior: smooth; }
        body {
            font-family: 'Poppins', sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: var(--light-color);
            overflow-x: hidden;
        }
        h1, h2, h3, h4 {
            font-family: 'Montserrat', sans-serif;
            font-weight: 700;
            margin-bottom: 1rem;
            color: var(--dark-color);
        }
        h1 { font-size: 2.8rem; line-height: 1.2; }
        h2 {
            font-size: 2.2rem;
            position: relative;
            padding-bottom: 0.5rem;
            margin-bottom: 2rem;
        }
        h2:after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            width: 70px;
            height: 4px;
            background: linear-gradient(to right, var(--primary-color), var(--secondary-color));
            border-radius: 2px;
        }
        .section-title-center { text-align: center; }
        .section-title-center h2:after { left: 50%; transform: translateX(-50%); }
        .container {
            width: 90%;
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 20px;
        }
        section { padding: 5rem 0; }
        .btn {
            display: inline-block;
            padding: 0.8rem 1.8rem;
            border-radius: 50px;
            font-weight: 600;
            cursor: pointer;
            transition: var(--transition);
            border: none;
            font-family: 'Montserrat', sans-serif;
        }
        .btn-primary {
            background: linear-gradient(to right, var(--primary-color), var(--secondary-color));
            color: white;
            box-shadow: var(--shadow);
        }
        .btn-primary:hover {
            transform: translateY(-3px);
            box-shadow: 0 15px 25px rgba(58, 134, 255, 0.2);
        }
        .btn-outline {
            background: transparent;
            color: var(--primary-color);
            border: 2px solid var(--primary-color);
        }
        .btn-outline:hover {
            background: var(--primary-color);
            color: white;
        }
        header {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            z-index: 1000;
            background-color: rgba(255, 255, 255, 0.95);
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
            padding: 1rem 0;
            transition: var(--transition);
        }
        header.scrolled { padding: 0.7rem 0; }
        .nav-container {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .logo {
            font-size: 1.8rem;
            font-weight: 700;
            color: var(--dark-color);
        }
        .logo span { color: var(--primary-color); }
        .nav-links {
            display: flex;
            gap: 2rem;
            align-items: center;
            list-style: none;
            margin: 0;
            padding: 0;
        }
        .nav-links li {
            margin: 0;
        }
        .nav-links a {
            font-weight: 600;
            position: relative;
        }
        .nav-links a:after {
            content: '';
            position: absolute;
            bottom: -5px;
            left: 0;
            width: 0;
            height: 2px;
            background-color: var(--primary-color);
            transition: var(--transition);
        }
        .nav-links a:hover:after { width: 100%; }
        .hamburger {
            display: none;
            cursor: pointer;
            font-size: 1.5rem;
        }
        .hero {
            padding-top: 10rem;
            padding-bottom: 5rem;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            position: relative;
            overflow: hidden;
        }
        .hero:before {
            content: '';
            position: absolute;
            top: -50%;
            right: -20%;
            width: 70%;
            height: 150%;
            background: linear-gradient(45deg, rgba(58, 134, 255, 0.1) 0%, rgba(131, 56, 236, 0.1) 100%);
            border-radius: 50%;
            z-index: 0;
        }
        .hero-content {
            display: flex;
            align-items: center;
            justify-content: space-between;
            position: relative;
            z-index: 1;
        }
        .hero-text { flex: 1; max-width: 600px; }
        .hero-text p { font-size: 1.2rem; margin-bottom: 2rem; }
        .hero-btns { display: flex; gap: 1rem; }
        .hero-image {
            flex: 1;
            display: flex;
            justify-content: center;
            align-items: center;
        }
        .profile-img-container {
            width: 350px;
            height: 350px;
            border-radius: 50%;
            overflow: hidden;
            border: 10px solid white;
            box-shadow: var(--shadow);
            animation: float 6s ease-in-out infinite;
        }
        .profile-img-container img {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }
        .about { background-color: white; }
        .about-content {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 3rem;
            align-items: center;
        }
        .contact-info { margin-top: 2rem; }
        .contact-item {
            display: flex;
            align-items: center;
            margin-bottom: 1rem;
        }
        .contact-item i {
            width: 40px;
            height: 40px;
            background-color: rgba(58, 134, 255, 0.1);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-right: 1rem;
            color: var(--primary-color);
        }
        .edu-item {
            background-color: white;
            border-radius: 10px;
            padding: 2rem;
            margin-bottom: 2rem;
            box-shadow: var(--shadow);
            transition: var(--transition);
        }
        .edu-item:hover { transform: translateY(-10px); }
        .edu-date {
            display: inline-block;
            background-color: rgba(58, 134, 255, 0.1);
            color: var(--primary-color);
            padding: 0.3rem 1rem;
            border-radius: 50px;
            font-weight: 600;
            margin-bottom: 1rem;
        }
        .experience-item {
            background-color: white;
            border-radius: 10px;
            padding: 2rem;
            margin-bottom: 2rem;
            box-shadow: var(--shadow);
            transition: var(--transition);
        }
        .experience-item:hover { transform: translateY(-5px); }
        .experience-type {
            display: inline-block;
            background: linear-gradient(to right, var(--primary-color), var(--secondary-color));
            color: white;
            padding: 0.3rem 1rem;
            border-radius: 50px;
            font-weight: 600;
            margin-bottom: 1rem;
        }
        .project-link {
            display: inline-flex;
            align-items: center;
            color: var(--primary-color);
            font-weight: 600;
            margin-top: 1rem;
        }
        .project-link i {
            margin-left: 0.5rem;
            transition: var(--transition);
        }
        .project-link:hover i { transform: translateX(5px); }
        .skills-container {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 2rem;
        }
        .skill-category {
            background-color: white;
            border-radius: 10px;
            padding: 2rem;
            box-shadow: var(--shadow);
        }
        .skill-list {
            display: flex;
            flex-wrap: wrap;
            gap: 0.8rem;
            margin-top: 1rem;
        }
        .skill-tag {
            background-color: rgba(58, 134, 255, 0.1);
            color: var(--primary-color);
            padding: 0.4rem 1rem;
            border-radius: 50px;
            font-size: 0.9rem;
            font-weight: 500;
            transition: var(--transition);
            cursor: default;
        }
        .skill-tag:hover {
            background-color: var(--primary-color);
            color: white;
        }
        .languages {
            display: flex;
            flex-wrap: wrap;
            gap: 1rem;
            margin-top: 1rem;
        }
        .language-item {
            display: flex;
            flex-direction: column;
            align-items: center;
            background-color: white;
            padding: 1rem;
            border-radius: 10px;
            box-shadow: var(--shadow);
            min-width: 100px;
        }
        .language-flag { font-size: 2rem; margin-bottom: 0.5rem; }
        .references-container {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 2rem;
        }
        .reference-item {
            background-color: white;
            border-radius: 10px;
            padding: 2rem;
            box-shadow: var(--shadow);
            text-align: center;
            transition: var(--transition);
        }
        .reference-item:hover { transform: translateY(-10px); }
        .reference-icon {
            width: 70px;
            height: 70px;
            background: linear-gradient(to right, var(--primary-color), var(--secondary-color));
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto 1rem;
            color: white;
            font-size: 1.8rem;
        }
        .contact-form {
            background-color: white;
            border-radius: 10px;
            padding: 2rem;
            box-shadow: var(--shadow);
            max-width: 600px;
            margin: 0 auto;
        }
        .form-group { margin-bottom: 1.5rem; }
        .form-group label {
            display: block;
            margin-bottom: 0.5rem;
            font-weight: 600;
        }
        .form-control {
            width: 100%;
            padding: 0.8rem;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-family: 'Poppins', sans-serif;
        }
        .form-control:focus {
            outline: none;
            border-color: var(--primary-color);
            box-shadow: 0 0 0 2px rgba(58, 134, 255, 0.2);
        }
        textarea.form-control { min-height: 150px; resize: vertical; }
        footer {
            background-color: var(--dark-color);
            color: white;
            padding: 3rem 0;
            text-align: center;
        }
        .social-links {
            display: flex;
            gap: 1.5rem;
            margin: 2rem 0;
            justify-content: center;
        }
        .social-links a {
            width: 45px;
            height: 45px;
            background-color: rgba(255, 255, 255, 0.1);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.2rem;
            transition: var(--transition);
        }
        .social-links a:hover {
            background-color: var(--primary-color);
            transform: translateY(-5px);
        }
        .copyright { color: rgba(255, 255, 255, 0.7); font-size: 0.9rem; }
        @keyframes fadeInUp {
            from { opacity: 0; transform: translateY(30px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes float {
            0% { transform: translateY(0); }
            50% { transform: translateY(-20px); }
            100% { transform: translateY(0); }
        }
        @media (max-width: 992px) {
            h1 { font-size: 2.4rem; }
            h2 { font-size: 1.8rem; }
            .hero-content { flex-direction: column; text-align: center; }
            .hero-text { margin-bottom: 3rem; }
            .profile-img-container { width: 280px; height: 280px; }
            .nav-links { gap: 1.5rem; }
        }
        @media (max-width: 768px) {
            .nav-links {
                position: fixed;
                top: 70px;
                left: 0;
                width: 100%;
                background-color: white;
                flex-direction: column;
                align-items: center;
                padding: 2rem 0;
                box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
                transform: translateY(-100%);
                opacity: 0;
                transition: var(--transition);
                z-index: 999;
                list-style: none;
                margin: 0;
            }
            .nav-links li {
                margin: 0.5rem 0;
            }
            .nav-links.active {
                transform: translateY(0);
                opacity: 1;
            }
            .hamburger { display: block; }
            .hero { padding-top: 8rem; }
        }
        @media (max-width: 576px) {
            section { padding: 3rem 0; }
            h1 { font-size: 2rem; }
            h2 { font-size: 1.6rem; }
            .profile-img-container { width: 240px; height: 240px; }
        }
    </style>
</head>
<body>
    <header id="header">
        <div class="container nav-container">
            <div class="logo">Earl<span>Jhon</span></div>
            <div class="hamburger" id="hamburger">
                <i class="fas fa-bars"></i>
            </div>
            <nav>
                <ul class="nav-links" id="nav-links">
                    <li><a href="#home">🏠</a></li>
                    <li><a href="#about">👨‍💻</a></li>
                    <li><a href="#education">🎓</a></li>
                    <li><a href="#experience">💼</a></li>
                    <li><a href="#skills">⚡</a></li>
                    <li><a href="#references">📝</a></li>
                    <li><a href="#contact" class="btn btn-outline">📧</a></li>
                </ul>
            </nav>
        </div>
    </header>

    <section class="hero" id="home">
        <div class="container hero-content">
            <div class="hero-text">
                <h1 id="hero-name">Earl Jhon D. Dimla</h1>
                <p id="hero-description">Mobile App Developer & Software Engineer specializing in Android development, web platforms, and systems programming.</p>
                <div class="hero-btns">
                    <a href="#contact" class="btn btn-primary">Get In Touch</a>
                    <a href="#experience" class="btn btn-outline">View Projects</a>
                </div>
            </div>
            <div class="hero-image">
                <div class="profile-img-container">
                    <img src="/img/1by1.png" alt="Earl Jhon D. Dimla" id="profile-pic" onerror="this.src='/api/profile-image'">
                </div>
            </div>
        </div>
    </section>

    <section class="about" id="about">
        <div class="container">
            <h2 class="section-title-center">About Me</h2>
            <div class="about-content">
                <div class="about-text">
                    <p id="about-text">Loading...</p>
                    <div class="contact-info">
                        <div class="contact-item">
                            <i class="fas fa-map-marker-alt"></i>
                            <span id="address">130 Sampaguita St. Greenheights Newtown Subd., Antipolo City, 1670</span>
                        </div>
                        <div class="contact-item">
                            <i class="fas fa-envelope"></i>
                            <span id="email">ddimlaearljhon@gmail.com</span>
                        </div>
                        <div class="contact-item">
                            <i class="fas fa-phone"></i>
                            <span id="phone">+639503910307</span>
                        </div>
                    </div>
                </div>
                <div class="about-stats" id="education-section">
                    <!-- Will be populated by JavaScript -->
                </div>
            </div>
        </div>
    </section>

    <section class="education" id="education">
        <div class="container">
            <h2 class="section-title-center">Education & Achievement</h2>
            <div id="education-list">
                <!-- Will be populated by JavaScript -->
            </div>
        </div>
    </section>

    <section class="experience" id="experience">
        <div class="container">
            <h2 class="section-title-center">Projects & Experience</h2>
            <div id="projects-list">
                <!-- Will be populated by JavaScript -->
            </div>
        </div>
    </section>

    <section class="skills" id="skills">
        <div class="container">
            <h2 class="section-title-center">Skills & Interests</h2>
            <div class="skills-container" id="skills-list">
                <!-- Will be populated by JavaScript -->
            </div>
        </div>
    </section>

    <section class="references" id="references">
        <div class="container">
            <h2 class="section-title-center">References</h2>
            <div class="references-container" id="references-list">
                <!-- Will be populated by JavaScript -->
            </div>
        </div>
    </section>

    <section id="contact">
        <div class="container">
            <h2 class="section-title-center">Contact Me</h2>
            <div class="contact-form">
                <form id="contactForm">
                    <div class="form-group">
                        <label for="name">Name</label>
                        <input type="text" id="name" name="name" class="form-control" required>
                    </div>
                    <div class="form-group">
                        <label for="email">Email</label>
                        <input type="email" id="email" name="email" class="form-control" required>
                    </div>
                    <div class="form-group">
                        <label for="subject">Subject</label>
                        <input type="text" id="subject" name="subject" class="form-control">
                    </div>
                    <div class="form-group">
                        <label for="message">Message</label>
                        <textarea id="message" name="message" class="form-control" required></textarea>
                    </div>
                    <button type="submit" class="btn btn-primary">Send Message</button>
                    <div id="form-message" style="margin-top: 1rem;"></div>
                </form>
            </div>
        </div>
    </section>

    <footer>
        <div class="container">
            <div class="footer-content">
                <h2>Get In Touch</h2>
                <p>Feel free to reach out for collaboration, opportunities, or just to connect!</p>
                <div class="social-links">
                    <a href="mailto:ddimlaearljhon@gmail.com"><i class="fas fa-envelope"></i></a>
                    <a href="tel:+639503910307"><i class="fas fa-phone"></i></a>
                    <a href="#"><i class="fab fa-linkedin-in"></i></a>
                    <a href="#"><i class="fab fa-github"></i></a>
                </div>
                <p class="copyright">© <span id="current-year"></span> Earl Jhon D. Dimla. All rights reserved.</p>
                <p class="copyright">Visitor count: <span id="visitor-count">0</span></p>
            </div>
        </div>
    </footer>

    <script>
        // Set current year
        document.getElementById('current-year').textContent = new Date().getFullYear();

        // Mobile Navigation Toggle
        const hamburger = document.getElementById('hamburger');
        const navLinks = document.getElementById('nav-links');

        hamburger.addEventListener('click', () => {
            navLinks.classList.toggle('active');
            hamburger.querySelector('i').classList.toggle('fa-bars');
            hamburger.querySelector('i').classList.toggle('fa-times');
        });

        // Close mobile menu when clicking on a link
        document.querySelectorAll('.nav-links a').forEach(link => {
            link.addEventListener('click', () => {
                navLinks.classList.remove('active');
                hamburger.querySelector('i').classList.remove('fa-times');
                hamburger.querySelector('i').classList.add('fa-bars');
            });
        });

        // Header scroll effect
        window.addEventListener('scroll', () => {
            const header = document.getElementById('header');
            if (window.scrollY > 50) {
                header.classList.add('scrolled');
            } else {
                header.classList.remove('scrolled');
            }
        });

        // Fetch portfolio data from Flask API
        async function loadPortfolioData() {
            try {
                const response = await fetch('/api/portfolio');
                const data = await response.json();

                if (data.success) {
                    updatePageWithData(data.data);
                    updateVisitorCount();
                }
            } catch (error) {
                console.error('Error loading portfolio data:', error);
                loadDefaultData();
            }
        }

        function updatePageWithData(portfolio) {
            // Personal Info
            document.getElementById('hero-name').textContent = portfolio.personal_info.name;
            document.getElementById('hero-description').textContent = portfolio.personal_info.about;
            document.getElementById('about-text').textContent = portfolio.personal_info.about;
            document.getElementById('email').textContent = portfolio.personal_info.email;
            document.getElementById('phone').textContent = portfolio.personal_info.phone;

            // Education
            const educationSection = document.getElementById('education-section');
            const educationList = document.getElementById('education-list');

            if (portfolio.education && portfolio.education.length > 0) {
                const edu = portfolio.education[0];
                educationSection.innerHTML = `
                    <div class="edu-item">
                        <div class="edu-date">${edu.start_date} - ${edu.end_date || 'Present'}</div>
                        <h3>${edu.institution}</h3>
                        <p><strong>${edu.degree} - ${edu.field}</strong></p>
                        <p>${edu.description}</p>
                        <p><strong>GPA:</strong> ${edu.gpa}</p>
                        <p><strong>Awards:</strong> ${edu.awards}</p>
                    </div>
                `;

                educationList.innerHTML = portfolio.education.map(edu => `
                    <div class="edu-item">
                        <div class="edu-date">${edu.start_date} - ${edu.end_date || 'Present'}</div>
                        <h3>${edu.institution}</h3>
                        <p><strong>${edu.degree} - ${edu.field}</strong></p>
                        <p>${edu.description}</p>
                    </div>
                `).join('');
            }

            // Projects
            const projectsList = document.getElementById('projects-list');
            if (portfolio.projects && portfolio.projects.length > 0) {
                projectsList.innerHTML = portfolio.projects.map(project => `
                    <div class="experience-item">
                        <div class="experience-type">${project.project_type}</div>
                        <h3>${project.title}</h3>
                        <p>${project.description}</p>
                        ${project.technologies ? `<p><strong>Technologies:</strong> ${project.technologies}</p>` : ''}
                        ${project.live_url ? `<a href="${project.live_url}" target="_blank" class="project-link">View Project <i class="fas fa-external-link-alt"></i></a>` : ''}
                    </div>
                `).join('');
            }

            // Skills
            const skillsList = document.getElementById('skills-list');
            if (portfolio.skills) {
                skillsList.innerHTML = Object.entries(portfolio.skills).map(([category, skills]) => `
                    <div class="skill-category">
                        <h3>${category}</h3>
                        <div class="skill-list">
                            ${skills.map(skill => `
                                <span class="skill-tag" title="${skill.proficiency}% proficiency">${skill.name}</span>
                            `).join('')}
                        </div>
                    </div>
                `).join('');
            }

            // References
            const referencesList = document.getElementById('references-list');
            if (portfolio.references && portfolio.references.length > 0) {
                referencesList.innerHTML = portfolio.references.map(ref => `
                    <div class="reference-item">
                        <div class="reference-icon">
                            <i class="fas fa-user-graduate"></i>
                        </div>
                        <h3>${ref.name}</h3>
                        <p>${ref.title}</p>
                        <p>Phone: ${ref.phone}</p>
                    </div>
                `).join('');
            }

            // Languages
            const languagesSection = document.createElement('div');
            languagesSection.className = 'skill-category';
            languagesSection.innerHTML = `
                <h3>Languages</h3>
                <div class="languages">
                    ${portfolio.languages.map(lang => `
                        <div class="language-item">
                            <div class="language-flag">${lang.flag}</div>
                            <span>${lang.name}</span>
                            <small>${lang.level}</small>
                        </div>
                    `).join('')}
                </div>
            `;
            skillsList.appendChild(languagesSection);
        }

        async function updateVisitorCount() {
            try {
                const response = await fetch('/api/visitor-count');
                const data = await response.json();
                if (data.success) {
                    document.getElementById('visitor-count').textContent = data.count;
                }
            } catch (error) {
                console.error('Error updating visitor count:', error);
            }
        }

        function loadDefaultData() {
            // Load hardcoded data if API fails
            const defaultData = {
                personal_info: {
                    name: "Earl Jhon D. Dimla",
                    email: "ddimlaearljhon@gmail.com",
                    phone: "+639503910307",
                    about: "Mobile App Developer & Software Engineer specializing in Android development, web platforms, and systems programming."
                },
                education: [{
                    institution: "Polytechnic University of the Philippines",
                    degree: "College",
                    field: "Computer Science/Engineering",
                    start_date: "2021",
                    end_date: "2025",
                    description: "Merit Awardee with strong academic performance",
                    gpa: "1.78",
                    awards: "Meritorious Awardee: Final Average: 1.78"
                }],
                projects: [
                    {
                        title: "Optly",
                        description: "Designed and developed a mobile application focused on productivity and optimization concepts.",
                        project_type: "Mobile App",
                        technologies: "Android, Kotlin, XML",
                        live_url: null
                    },
                    {
                        title: "Planaburi",
                        description: "Built a planning and organization application emphasizing structured workflows and user productivity tools.",
                        project_type: "Mobile App",
                        technologies: "Android, Java, XML",
                        live_url: null
                    },
                    {
                        title: "Personal Tracker Web App",
                        description: "Web-based tracking system for monitoring personal activities and data management.",
                        project_type: "Web App",
                        technologies: "JavaScript, HTML, CSS",
                        live_url: "https://personal-tracker-2i7n.onrender.com"
                    }
                ],
                skills: {
                    "Programming Languages": [
                        { name: "Java", proficiency: 90 },
                        { name: "Kotlin", proficiency: 85 },
                        { name: "Python", proficiency: 80 }
                    ],
                    "Mobile Development": [
                        { name: "Android Development", proficiency: 85 },
                        { name: "XML UI Design", proficiency: 80 }
                    ]
                },
                references: [
                    { name: "Andrey S. Pastrana", title: "Undergraduate Student", phone: "09606103829" },
                    { name: "Djon Aren Fernan C. Viray", title: "Undergraduate Student", phone: "09627788654" }
                ],
                languages: [
                    { name: "English", level: "Fluent", flag: "🇺🇸" },
                    { name: "Filipino", level: "Native", flag: "🇵🇭" }
                ]
            };

            updatePageWithData(defaultData);
            document.getElementById('visitor-count').textContent = "0";
        }

        // Contact form submission
        document.getElementById('contactForm').addEventListener('submit', async function(e) {
            e.preventDefault();

            const form = e.target;
            const formData = {
                name: form.name.value,
                email: form.email.value,
                subject: form.subject.value,
                message: form.message.value
            };

            const messageDiv = document.getElementById('form-message');
            messageDiv.innerHTML = '<p style="color: var(--primary-color);">Sending message...</p>';

            try {
                const response = await fetch('/api/contact', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(formData)
                });

                const data = await response.json();

                if (data.success) {
                    messageDiv.innerHTML = '<p style="color: var(--success-color);">Message sent successfully!</p>';
                    form.reset();
                } else {
                    messageDiv.innerHTML = `<p style="color: var(--accent-color);">Error: ${data.error || 'Failed to send message'}</p>`;
                }
            } catch (error) {
                messageDiv.innerHTML = '<p style="color: var(--accent-color);">Failed to send message. Please try again.</p>';
                console.error('Error sending message:', error);
            }
        });

        // Load portfolio data when page loads
        document.addEventListener('DOMContentLoaded', loadPortfolioData);
    </script>
</body>
</html>
'''


# ========== DATABASE FUNCTIONS ==========
def get_db():
    """Get database connection"""
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(app.config['DATABASE'])
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_connection(exception):
    """Close database connection"""
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()


def init_db():
    """Initialize database with tables and default data"""
    with app.app_context():
        db = get_db()
        cursor = db.cursor()

        # Create tables
        cursor.executescript('''
            CREATE TABLE IF NOT EXISTS portfolio_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_type TEXT NOT NULL,
                content TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS site_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                visitor_count INTEGER DEFAULT 0,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject TEXT,
                message TEXT NOT NULL,
                read INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        ''')

        # Initialize site stats
        cursor.execute("SELECT COUNT(*) FROM site_stats")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO site_stats (visitor_count) VALUES (0)")

        # Initialize portfolio data if empty
        cursor.execute("SELECT COUNT(*) FROM portfolio_data")
        if cursor.fetchone()[0] == 0:
            # Default portfolio data
            default_data = [
                ('personal_info', json.dumps({
                    'name': 'Earl Jhon D. Dimla',
                    'email': 'ddimlaearljhon@gmail.com',
                    'phone': '+639503910307',
                    'location': 'Antipolo City, Philippines',
                    'address': '130 Sampaguita St. Greenheights Newtown Subd., Antipolo City, 1670',
                    'about': 'Mobile App Developer & Software Engineer specializing in Android development, web platforms, and systems programming. Passionate about creating innovative solutions through code.'
                })),
                ('education', json.dumps([{
                    'institution': 'Polytechnic University of the Philippines',
                    'degree': 'College',
                    'field': 'Computer Science/Engineering',
                    'start_date': '2021',
                    'end_date': '2025',
                    'description': 'Merit Awardee with strong academic performance',
                    'gpa': '1.78',
                    'awards': 'Meritorious Awardee: Final Average: 1.78'
                }])),
                ('projects', json.dumps([
                    {
                        'title': 'Optly',
                        'description': 'Designed and developed a mobile application focused on productivity and optimization concepts; gained experience in full app lifecycle, iteration, and post-project evaluation.',
                        'project_type': 'Mobile Application Development',
                        'technologies': 'Android, Kotlin, XML',
                        'github_url': None,
                        'live_url': None,
                        'featured': True
                    },
                    {
                        'title': 'Planaburi',
                        'description': 'Built a planning and organization application emphasizing structured workflows and user productivity tools.',
                        'project_type': 'Mobile Application Development',
                        'technologies': 'Android, Java, XML',
                        'github_url': None,
                        'live_url': None,
                        'featured': True
                    },
                    {
                        'title': 'Fitness Rat',
                        'description': 'Currently developing a fitness-focused mobile application; working on feature architecture, UI design, and ongoing implementation.',
                        'project_type': 'Mobile Application Development',
                        'technologies': 'Android, Kotlin, UI Design',
                        'github_url': None,
                        'live_url': None,
                        'featured': False
                    },
                    {
                        'title': 'Personal Tracker Web App',
                        'description': 'Built a web-based tracking system for monitoring personal activities and data management.',
                        'project_type': 'Web Development',
                        'technologies': 'JavaScript, HTML, CSS',
                        'github_url': None,
                        'live_url': 'https://personal-tracker-2i7n.onrender.com',
                        'featured': True
                    },
                    {
                        'title': 'SuperOS',
                        'description': 'Created a custom operating system project to explore low-level computing concepts, system architecture, and software engineering fundamentals.',
                        'project_type': 'Systems Development',
                        'technologies': 'C, Assembly, Operating Systems',
                        'github_url': None,
                        'live_url': None,
                        'featured': True
                    },
                    {
                        'title': 'DSA Book Web Platform',
                        'description': 'Led the development of the DSA Book educational website, overseeing technical architecture, feature planning, and implementation.',
                        'project_type': 'Leadership & Activities',
                        'technologies': 'JavaScript, HTML, CSS, Full-Stack',
                        'github_url': None,
                        'live_url': 'https://thedsabook.onrender.com',
                        'featured': True
                    }
                ])),
                ('skills', json.dumps({
                    'Programming Languages': [
                        {'name': 'Java', 'proficiency': 90},
                        {'name': 'Kotlin', 'proficiency': 85},
                        {'name': 'Python', 'proficiency': 80},
                        {'name': 'C/C++', 'proficiency': 75},
                        {'name': 'JavaScript', 'proficiency': 80},
                        {'name': 'C#', 'proficiency': 70},
                        {'name': 'Rust', 'proficiency': 65},
                        {'name': 'HTML/CSS', 'proficiency': 85},
                        {'name': 'XML', 'proficiency': 80}
                    ],
                    'Mobile Development': [
                        {'name': 'Android App Development', 'proficiency': 85},
                        {'name': 'XML UI Design', 'proficiency': 80},
                        {'name': 'Gradle', 'proficiency': 75},
                        {'name': 'App Lifecycle Management', 'proficiency': 80}
                    ],
                    'Web Development': [
                        {'name': 'Full-Stack Development', 'proficiency': 75},
                        {'name': 'Frontend Development', 'proficiency': 80},
                        {'name': 'Backend Development', 'proficiency': 70},
                        {'name': 'Web Deployment', 'proficiency': 75}
                    ],
                    'Embedded Systems': [
                        {'name': 'Arduino', 'proficiency': 70},
                        {'name': 'ESP32', 'proficiency': 65},
                        {'name': 'Wiring Projects', 'proficiency': 70},
                        {'name': 'PCB Design', 'proficiency': 65},
                        {'name': 'Electrical Circuit Design', 'proficiency': 60},
                        {'name': 'Microcontroller Programming', 'proficiency': 70}
                    ],
                    'Systems & Software': [
                        {'name': 'Operating System Design', 'proficiency': 70},
                        {'name': 'Software Architecture', 'proficiency': 75},
                        {'name': 'UI/UX Design', 'proficiency': 70},
                        {'name': 'Debugging & Testing', 'proficiency': 80},
                        {'name': 'Agile Workflow', 'proficiency': 75},
                        {'name': 'Project Leadership', 'proficiency': 80}
                    ]
                })),
                ('experience', json.dumps([
                    {
                        'title': 'Lead Engineer',
                        'company': 'DSA Book Web Platform',
                        'description': 'Led the development of the DSA Book educational website, overseeing technical architecture, feature planning, and implementation.',
                        'start_date': '2023',
                        'end_date': None,
                        'current': True,
                        'location': 'Remote'
                    },
                    {
                        'title': 'Mobile App Developer',
                        'company': 'Personal Projects',
                        'description': 'Developed multiple Android applications focusing on productivity, fitness, and organization tools.',
                        'start_date': '2022',
                        'end_date': None,
                        'current': True,
                        'location': 'Remote'
                    }
                ])),
                ('references', json.dumps([
                    {
                        'name': 'Andrey S. Pastrana',
                        'title': 'Undergraduate Student',
                        'phone': '09606103829'
                    },
                    {
                        'name': 'Djon Aren Fernan C. Viray',
                        'title': 'Undergraduate Student',
                        'phone': '09627788654'
                    },
                    {
                        'name': 'Clark Kenneth Tanion',
                        'title': 'Undergraduate Student',
                        'phone': '09985579602'
                    }
                ])),
                ('languages', json.dumps([
                    {'name': 'English', 'level': 'Fluent', 'flag': '🇺🇸'},
                    {'name': 'Filipino', 'level': 'Native', 'flag': '🇵🇭'},
                    {'name': 'Korean', 'level': 'Basic', 'flag': '🇰🇷'},
                    {'name': 'Japanese', 'level': 'Basic', 'flag': '🇯🇵'},
                    {'name': 'Spanish', 'level': 'Basic', 'flag': '🇪🇸'}
                ]))
            ]

            cursor.executemany(
                "INSERT INTO portfolio_data (data_type, content) VALUES (?, ?)",
                default_data
            )

        db.commit()


def increment_visitor_count():
    """Increment visitor count in database"""
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("UPDATE site_stats SET visitor_count = visitor_count + 1")
        db.commit()
    except Exception as e:
        app.logger.error(f"Error incrementing visitor count: {e}")


def get_visitor_count():
    """Get current visitor count"""
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT visitor_count FROM site_stats LIMIT 1")
        result = cursor.fetchone()
        return result[0] if result else 0
    except Exception as e:
        app.logger.error(f"Error getting visitor count: {e}")
        return 0


def get_portfolio_data():
    """Get all portfolio data from database"""
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT data_type, content FROM portfolio_data")
        rows = cursor.fetchall()

        portfolio = {}
        for row in rows:
            portfolio[row['data_type']] = json.loads(row['content'])

        return portfolio
    except Exception as e:
        app.logger.error(f"Error getting portfolio data: {e}")
        return {}


# ========== API ROUTES ==========
@app.route('/')
def index():
    """Serve the main portfolio page"""
    increment_visitor_count()
    return render_template_string(HTML_TEMPLATE)


@app.route('/api/portfolio', methods=['GET'])
def api_portfolio():
    """Get complete portfolio data as JSON"""
    try:
        portfolio = get_portfolio_data()

        # Build complete response
        response = {
            'success': True,
            'data': {
                'personal_info': portfolio.get('personal_info', {}),
                'education': portfolio.get('education', []),
                'experience': portfolio.get('experience', []),
                'projects': portfolio.get('projects', []),
                'skills': portfolio.get('skills', {}),
                'references': portfolio.get('references', []),
                'languages': portfolio.get('languages', []),
                'stats': {
                    'visitor_count': get_visitor_count(),
                    'project_count': len(portfolio.get('projects', [])),
                    'skill_count': sum(len(skills) for skills in portfolio.get('skills', {}).values())
                }
            }
        }

        return jsonify(response)

    except Exception as e:
        app.logger.error(f"Error in /api/portfolio: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to load portfolio data'
        }), 500


@app.route('/api/visitor-count', methods=['GET'])
def api_visitor_count():
    """Get visitor count"""
    try:
        count = get_visitor_count()
        return jsonify({
            'success': True,
            'count': count
        })
    except Exception as e:
        app.logger.error(f"Error getting visitor count: {e}")
        return jsonify({
            'success': False,
            'count': 0
        })


@app.route('/api/contact', methods=['POST'])
def api_contact():
    """Handle contact form submission"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400

        # Validate required fields
        required_fields = ['name', 'email', 'message']
        for field in required_fields:
            if field not in data or not data[field].strip():
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400

        # Validate email
        try:
            validate_email(data['email'])
        except EmailNotValidError as e:
            return jsonify({
                'success': False,
                'error': str(e)
            }), 400

        # Save message to database
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            INSERT INTO messages (name, email, subject, message)
            VALUES (?, ?, ?, ?)
        ''', (
            data['name'].strip(),
            data['email'].strip(),
            data.get('subject', '').strip(),
            data['message'].strip()
        ))
        db.commit()

        return jsonify({
            'success': True,
            'message': 'Message sent successfully'
        })

    except Exception as e:
        app.logger.error(f"Error handling contact: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to send message'
        }), 500


@app.route('/api/profile-image', methods=['GET'])
def api_profile_image():
    """Serve profile image from img folder with fallback"""
    try:
        image_path = os.path.join(os.getcwd(), 'img', '1by1.png')
        if os.path.exists(image_path):
            return send_from_directory('img', '1by1.png')
        else:
            # Fallback to placeholder if image doesn't exist
            from flask import redirect
            return redirect('https://via.placeholder.com/350x350/3a86ff/ffffff?text=Earl+Jhon')
    except Exception as e:
        app.logger.error(f"Error serving profile image: {e}")
        # Fallback to placeholder on error
        from flask import redirect
        return redirect('https://via.placeholder.com/350x350/3a86ff/ffffff?text=Error')


@app.route('/img/<path:filename>')
def serve_image(filename):
    """Serve files from img folder"""
    try:
        return send_from_directory('img', filename)
    except FileNotFoundError:
        abort(404)
    except Exception as e:
        app.logger.error(f"Error serving image {filename}: {e}")
        abort(500)


# ========== ADMIN ROUTES (Basic) ==========
@app.route('/admin/stats', methods=['GET'])
def admin_stats():
    """Admin statistics (basic)"""
    try:
        db = get_db()
        cursor = db.cursor()

        # Get message count
        cursor.execute("SELECT COUNT(*) as total, SUM(CASE WHEN read = 0 THEN 1 ELSE 0 END) as unread FROM messages")
        messages = cursor.fetchone()

        # Get visitor count
        count = get_visitor_count()

        return jsonify({
            'success': True,
            'stats': {
                'visitor_count': count,
                'total_messages': messages[0] if messages else 0,
                'unread_messages': messages[1] if messages else 0
            }
        })
    except Exception as e:
        app.logger.error(f"Error getting admin stats: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to get statistics'
        }), 500


# ========== APPLICATION INITIALIZATION ==========
if __name__ == '__main__':
    # Initialize database
    init_db()

    # Run the Flask application
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'

    print(f"""
    ===========================================
    Earl Jhon D. Dimla Portfolio Backend
    ===========================================
    Server running on: http://localhost:{port}
    API Endpoints:
      GET  /                    - Portfolio website
      GET  /api/portfolio       - Portfolio data (JSON)
      GET  /api/visitor-count   - Visitor count
      POST /api/contact         - Submit contact form
      GET  /admin/stats         - Admin statistics
    ===========================================
    """)

    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug
    )
# CS-499 Professional Self-Assessment

**Michael Daniel**  
CS-499 Computer Science Capstone, Southern New Hampshire University

I started this program with an associate degree in Network Services Technology and a full-time job in retail order fulfillment. I already had hands-on experience with networks, working with hardware, and keeping systems running. What I didn't have extensive experience with was software development. I had dabbled over the years with learning some web development and basic Ruby, and I had taken a few programming classes before. I decided that pursuing a computer science degree from SNHU would help me fill in a gap in my professional knowledge of computing. Especially as the IT and infrastructure side of the field moves more and more toward automation and infrastructure as code.

The projects I chose to enhance for this class reflect the career path I plan to pursue after graduation. I believe my most realistic path into technology is through IT infrastructure and cloud engineering. Several aspects of my enhancements relate to this, such as using Docker for MongoDB, working with security and access controls, and writing scripts to benchmark and measure what my enhancements actually achieved.

## Collaborating in a Team Environment

The best example of collaboration in my program came from IDS-410 Problem Solving Social Change, which I took the term before this capstone. My final project there was a social change action plan on algorithmic bias in criminal justice risk assessment tools, specifically COMPAS. This class had us do several peer review exercises over several weeks to help us shape and prepare to write our final projects. This allowed for suggestions and feedback in both directions, and both were very useful when working on the project.

I reviewed a classmate's project on cybersecurity awareness, which focused on training and workshops for vulnerable groups. I suggested looking beyond individual behavior because many of those groups still have to use government, benefits, and healthcare systems regardless of how secure those systems are. I also suggested including rural communities, where limited broadband and fewer public resources can make training harder to reach, and considering stronger data-protection requirements so the responsibility does not fall entirely on individual users. I tried to build on the approach he had already chosen rather than replace it with my own.

He later gave me feedback on my project as well, even though the class discussion did not use assigned review partners. He pointed out that I had named the communities affected by biased risk assessment tools but hadn't explained how those communities would actually participate in the process I was proposing. He suggested formerly incarcerated individuals, public defenders, families, and community advocacy groups helping shape the audit standards or speaking at hearings rather than being only the subject of them. He also wanted more detail on what my proposed audit would actually look for. I used his feedback when writing my final paper and built it into my proposed framework.

While we were working on different projects, it was still peer review and collaborative problem solving rather than team development. I had to explain a problem involving software systems making consequential decisions about people to classmates who weren't necessarily technical, consider a perspective I hadn't accounted for, and give feedback someone could actually use in their final paper. While we did have discussion posts and responses throughout the program, IDS-410 stood out to me because it really focused on peer feedback and did help shape what I turned in for my final paper.

CS-250 Software Development Lifecycle also gave me a good foundation for understanding how collaboration is organized on development teams. I studied Scrum, including user stories, sprint planning, sprint reviews, and retrospectives. We didn't have one overarching project that the students worked on together, but the course helped me understand how development teams organize work, feedback, and changing requirements. Working with a real team using a structure like this is something I expect to continue learning on the job.

## Communicating With Stakeholders

Most of my communication experience is about explaining a technical system to someone who doesn't have a technical background. I get a lot of practice with that at my current job since we use several different systems and pieces of equipment to fulfill customer orders. I get asked quite often about how to do something or why something is done in a particular way. Especially when customers have questions about the process, website, app, or check-in process itself.

This skill has also been used throughout the program. My IDS-410 project required writing an advocacy message for a general audience about a technical problem, which meant explaining how a risk assessment algorithm can affect bail and sentencing decisions without turning it into a novel. The code review video in this portfolio is aimed more toward technical peers and walks through the existing functionality, the weaknesses I found, and what I planned to do about them. I also wrote README files for each enhancement for anyone who wants to run the projects. They cover setup step by step, explain what a command is doing and why, and state the limitations I know about.

## Data Structures and Algorithms

My experience with data structures and algorithms really started when I took CS-300 Data Structures and Algorithms. That course did a good job of explaining the topic, and I enjoyed the projects we worked on. One that stands out is where we compared a vector, a hash table, and a binary search tree for the same problem and had to pick one based on how the data would actually be accessed. It was a good lesson that the structure that looks best at first glance isn't always the one that fits the access pattern.

Beyond the artifacts I chose to enhance for this class, CS-370 gave me some of the most algorithm-heavy work in the program. We built a deep Q-learning agent for a maze problem, used convolutional neural networks for image classification, and implemented reinforcement learning algorithms including REINFORCE and A2C. Getting the agent to converge was a very different kind of problem to debug than fixing a simple logic error. It was interesting dealing with a tuning problem where the code could technically run correctly but still not produce the behavior you wanted.

## Software Engineering and Databases

Taking CS-320 Software Testing, Automation, and Quality Assurance is where I really learned to treat testing as an integral part of software rather than something you do separately at the end. The habit of creating and running tests as I work is something that I used directly in this capstone.

CS-465 Full Stack Development gave me a realistic view of how all the pieces of an application connect. I built a travel booking application on the MEAN stack with an Angular single-page admin interface and used JWT authentication. I liked this class because the main project had us dealing with the database, API layer, front end, and authentication flow between them.

CS-340 Client/Server Development is where I first worked with MongoDB and Dash in my classes. I had played around with MongoDB while homelabbing in the past, but this was the first class I had that used it as part of a larger project. This is the origin of the Grazioso Salvare dashboard that I enhanced for both my first and third capstone enhancements.

One thing this project reinforced for me is how much easier software is to work with once it is broken into focused pieces. The single-file version worked, but the modular version is much easier to test, change, and add to later.

## Security

CS-305 Software Security was an interesting course. The main project had us working through a client scenario for a financial services company. I ran a vulnerability assessment on a Spring Boot application, used OWASP dependency scanning to find vulnerable libraries in code I hadn't written, implemented SHA-256 checksum verification and AES-256 encryption, and generated and deployed a self-signed certificate to get the application running over HTTPS.

The part that changed how I think about security was the dependency scanning. Most of the vulnerabilities in that project came from libraries the application depended on, not from the application code itself. You can write careful code and still ship a major problem if one of your dependencies is vulnerable. This class has made me much more careful about looking for risk in the dependencies I use in my projects. Especially anything I plan on releasing or exposing to the web.

That security mindset shows up in my capstone enhancements. I moved credentials out of source code and into environment configuration. Database filter input gets validated before it reaches MongoDB. The dashboard account also holds one permission on one collection because an application that only reads shouldn't be able to delete.

## My Goals

My goal after graduation is to move into IT infrastructure and cloud engineering. I'm planning to obtain the CCNA and AWS Solutions Architect Associate certifications after I graduate. I also do quite a few personal projects in my homelab and have a Proxmox setup that I use to actually practice my skills. My first bigger push after graduation will most likely be deeper study of enterprise networking while working toward the CCNA. I also want to keep using Python for scripting and automation, especially where it overlaps with infrastructure and cloud work.

IT and infrastructure work has increasingly moved toward code. Having a deeper understanding of how software is designed, tested, and secured makes me better prepared for the infrastructure side than if I had stayed only on the traditional IT side.

## How the Artifacts Fit Together

My portfolio contains three enhancements built from two artifacts.

The Grazioso Salvare dashboard is a Python application using Dash and MongoDB. I used this artifact for two of my enhancements. The Software Design and Engineering enhancement came first and restructured the original class project into a standalone modular application. The Databases enhancement came second and built on top of that first enhancement, which is why the starting point for the third enhancement is the finished version of the first. I like how this turned out because it also shows how I can take a project and continue improving it through different stages of development instead of treating each version as an unrelated assignment.

The second artifact is my C++ course advising program from CS-300, which I used for the Algorithms and Data Structures enhancement. I replaced a standard library container with a hash table I wrote myself so I could work through hashing, collision handling, resizing, and memory management directly. This gave me a much better understanding of what is happening underneath a standard library hash table. It also gave me a deeper appreciation for the massive amount of work the authors of these libraries have put into these projects.

Each of my enhancements has a narrative that explains what the artifact is, what I changed, what I learned, and what I'd still call a limitation. These documents cover the three areas this capstone asks for, and they're part of the evidence for what this program has taught me.

"""Built-in question bank.

Each row: (job_role, category, difficulty, question, expected_keywords, answer_outline, industry)
- expected_keywords: comma separated concepts a strong answer normally mentions. They drive the
  explainable rule-based evaluator and the "concepts to cover" hints in reports.
- answer_outline: pipe separated points used to build improved-answer outlines.
"""
IT = ""
Q = []


def add(role, category, difficulty, text, keywords, points, industry=IT):
    Q.append((role, category, difficulty, text, keywords, points, industry))


# ---------------------------------------------------------------- Frontend Developer
F = "Frontend Developer"
add(F, "technical", "beginner", "Explain the difference between let, const and var in JavaScript.",
    "scope,block scope,function scope,hoisting,reassign,immutable,temporal dead zone",
    "State scope rules for each|Explain hoisting and the temporal dead zone|Say when you prefer const and let")
add(F, "technical", "beginner", "How does CSS Flexbox differ from CSS Grid, and when would you use each?",
    "one-dimensional,two-dimensional,rows,columns,alignment,layout,responsive,gap",
    "Flexbox is one-dimensional, Grid is two-dimensional|Give a use case for each|Mention they can be combined")
add(F, "technical", "beginner", "What is the DOM and how does JavaScript interact with it?",
    "document object model,tree,nodes,query,event listener,manipulate,render",
    "Define the DOM as a tree of nodes|Show how scripts query and change it|Mention events and performance cost")
add(F, "technical", "intermediate", "What is the virtual DOM, and why is it useful in React?",
    "virtual dom,diffing,reconciliation,re-render,performance,state,batch",
    "Describe the in-memory representation|Explain diffing and reconciliation|Note it reduces direct DOM work")
add(F, "technical", "intermediate", "How would you make a web page accessible to keyboard and screen reader users?",
    "semantic html,aria,focus,keyboard,contrast,alt text,labels,wcag",
    "Use semantic elements first|Manage focus and keyboard order|Add ARIA only where needed and test with tools")
add(F, "technical", "intermediate", "How do you identify and fix a slow frontend page?",
    "lighthouse,profiling,bundle size,lazy loading,caching,images,core web vitals,memoization",
    "Measure before changing anything|Find the bottleneck (network, render, JS)|Fix it and re-measure")
add(F, "technical", "advanced", "Explain how the browser renders a page from receiving HTML to painting pixels.",
    "dom,cssom,render tree,layout,paint,composite,reflow,critical rendering path",
    "Parse HTML and CSS into DOM and CSSOM|Build render tree, layout, paint, composite|Mention what triggers reflow")
add(F, "technical", "advanced", "How would you design state management for a large React application?",
    "context,reducer,redux,server state,react query,colocate,normalize,selectors",
    "Separate server state from UI state|Keep state close to where it is used|Justify any global store you choose")
add(F, "coding", "beginner", "Write a function that debounces another function. Explain how it works.",
    "setTimeout,clearTimeout,closure,delay,arguments,this",
    "Return a wrapper that resets a timer|Use a closure to hold the timer id|Explain where you would use it")
add(F, "coding", "intermediate", "How would you implement a reusable search input with suggestions in React?",
    "useState,useEffect,debounce,controlled component,keyboard,accessibility,abort,loading",
    "Controlled input with debounced requests|Handle loading, empty and error states|Support keyboard and ARIA")
add(F, "coding", "advanced", "Describe how you would implement infinite scrolling without hurting performance.",
    "intersection observer,pagination,virtualization,cursor,debounce,memory,placeholder",
    "Use IntersectionObserver rather than scroll events|Page data with a cursor|Virtualize long lists")
add(F, "hr", "beginner", "Tell me about yourself and your journey into frontend development.",
    "background,education,projects,skills,interest,goal",
    "Brief background|Key projects or skills|Why this role and what you want next")
add(F, "behavioral", "intermediate", "Tell me about a time a design or requirement changed late in a project. What did you do?",
    "situation,task,action,result,communicated,prioritized,stakeholder,learned",
    "Set the scene briefly|Describe your actions and communication|Give the measurable result and lesson")

# ---------------------------------------------------------------- Backend Developer
B = "Backend Developer"
add(B, "technical", "beginner", "What is a REST API and what makes an API RESTful?",
    "resource,http methods,stateless,status codes,json,endpoint,idempotent",
    "Resources and URLs|Use HTTP methods and status codes correctly|Statelessness")
add(B, "technical", "beginner", "Explain the difference between SQL and NoSQL databases.",
    "relational,schema,joins,transactions,acid,document,scalability,flexible",
    "Compare structure and consistency|Give example workloads for each|Say how you would choose")
add(B, "technical", "intermediate", "How does JWT authentication work, and what are its risks?",
    "token,signature,claims,expiry,refresh,stateless,https,revocation,storage",
    "Explain signed tokens and expiry|Describe access and refresh tokens|Name risks such as theft and revocation")
add(B, "technical", "intermediate", "What is database indexing and when can it hurt performance?",
    "index,b-tree,query,read,write overhead,cardinality,explain,composite",
    "Define how an index speeds lookups|Mention the write and storage cost|Show how you would verify with EXPLAIN")
add(B, "technical", "intermediate", "How do you prevent common security issues such as SQL injection and XSS?",
    "parameterized,orm,sanitize,escape,validation,csrf,content security policy,least privilege",
    "Use parameterized queries and ORM|Validate and escape output|Add layered defenses")
add(B, "technical", "advanced", "How would you design an API to handle sudden traffic spikes?",
    "caching,rate limiting,queue,horizontal scaling,load balancer,database,async,monitoring",
    "Find the bottleneck first|Cache and rate limit|Scale out and move work to queues")
add(B, "technical", "advanced", "Explain database transactions and isolation levels.",
    "acid,atomic,commit,rollback,isolation,dirty read,phantom,serializable,lock",
    "Define ACID|Describe isolation trade-offs|Give a practical example")
add(B, "coding", "beginner", "How would you validate and save user input in a Django REST Framework endpoint?",
    "serializer,validation,model,permission,status code,error,authentication",
    "Use a serializer for validation|Check permissions|Return clear errors and codes")
add(B, "coding", "intermediate", "How would you implement pagination for an endpoint returning thousands of records?",
    "limit,offset,cursor,page size,ordering,index,performance",
    "Choose offset vs cursor pagination|Keep ordering stable|Return metadata for the client")
add(B, "coding", "advanced", "Describe how you would implement a rate limiter for an API.",
    "token bucket,sliding window,redis,key,per user,headers,429,distributed",
    "Pick an algorithm|Decide the key (user or IP) and storage|Return 429 with retry hints")
add(B, "hr", "beginner", "Why are you interested in backend development?",
    "problem solving,data,systems,learning,projects,interest",
    "Personal motivation|Evidence from projects|Where you want to grow")
add(B, "behavioral", "intermediate", "Describe a time you debugged a difficult production or project issue.",
    "situation,task,action,result,logs,reproduce,root cause,fix,prevent",
    "Describe the symptom and impact|Explain how you found the root cause|State the fix and prevention")

# ---------------------------------------------------------------- Full-Stack Developer
S = "Full-Stack Developer"
add(S, "technical", "beginner", "Walk me through what happens when a user submits a login form in a React and Django app.",
    "request,api,validation,authentication,token,response,state,redirect,https",
    "Frontend validation and request|Backend authentication and token|Store token, update state, redirect")
add(S, "technical", "intermediate", "How do you handle authentication state across a React frontend and an API backend?",
    "jwt,access token,refresh token,interceptor,protected route,storage,logout,expiry",
    "Token storage and refresh|Protected routes|Handle expiry and logout")
add(S, "technical", "intermediate", "What is CORS and how do you configure it safely?",
    "origin,preflight,headers,allowed origins,credentials,browser,wildcard",
    "Explain same-origin policy|Allow only trusted origins|Mention preflight requests")
add(S, "technical", "advanced", "How would you structure a full-stack project so it stays maintainable as it grows?",
    "modules,separation of concerns,api contract,tests,environment,documentation,ci,naming",
    "Separate layers and modules|Agree an API contract|Automate tests and deployment")
add(S, "coding", "intermediate", "How would you build a form that saves data to an API and shows validation errors from the server?",
    "controlled,axios,fetch,error handling,loading,validation,status code,feedback",
    "Client validation first|Send request and show loading|Map server errors to fields")
add(S, "hr", "beginner", "What kind of projects have you enjoyed building the most, and why?",
    "project,learned,challenge,impact,team,technology",
    "Pick one project|Explain your contribution|Share what you learned")
add(S, "behavioral", "beginner", "Tell me about a time you learned a new technology quickly to finish a project.",
    "situation,task,action,result,documentation,practice,learned,deadline",
    "Context and deadline|How you learned|Outcome")

# ---------------------------------------------------------------- Software Engineer
E = "Software Engineer"
add(E, "technical", "beginner", "What is object-oriented programming and what are its four pillars?",
    "encapsulation,abstraction,inheritance,polymorphism,class,object,reuse",
    "Define OOP|Explain each pillar briefly|Give one example")
add(E, "technical", "beginner", "What is the difference between a stack and a queue?",
    "lifo,fifo,push,pop,enqueue,dequeue,use case",
    "Define each structure|Show the ordering rule|Give real uses")
add(E, "technical", "intermediate", "Explain time and space complexity and why they matter.",
    "big o,time,space,scalability,trade-off,input size,optimize",
    "Define Big O|Compare two approaches|Explain trade-offs")
add(E, "technical", "intermediate", "What is the difference between a process and a thread?",
    "process,thread,memory,context switch,concurrency,shared,synchronization",
    "Isolation vs shared memory|Costs of switching|Concurrency pitfalls")
add(E, "technical", "advanced", "How would you design a URL shortening service?",
    "hash,id generation,database,cache,redirect,scalability,collision,analytics",
    "Clarify requirements|Key generation and storage|Caching and scaling")
add(E, "technical", "advanced", "Explain how you would approach designing a system for real-time notifications.",
    "websocket,queue,push,pub/sub,scalability,delivery,retry,ordering",
    "Choose the delivery mechanism|Decouple with queues|Handle failures and scale")
add(E, "coding", "beginner", "How would you check whether a string is a palindrome? Explain your approach.",
    "two pointers,normalize,case,loop,complexity,edge cases",
    "Normalize input|Compare from both ends|State complexity and edge cases")
add(E, "coding", "intermediate", "How would you find duplicate values in a large list efficiently?",
    "hash set,dictionary,sorting,complexity,memory,trade-off",
    "Use a set for O(n)|Compare with sorting|Discuss memory trade-offs")
add(E, "coding", "advanced", "Describe how you would detect a cycle in a linked list.",
    "floyd,tortoise,hare,two pointers,hash set,complexity",
    "Fast and slow pointers|Why they meet|Complexity compared with a set")
add(E, "hr", "beginner", "Why do you want to work as a software engineer?",
    "problem solving,build,learn,impact,teamwork,passion",
    "Motivation|Evidence|Goals")
add(E, "behavioral", "intermediate", "Tell me about a time you disagreed with a teammate on a technical decision.",
    "situation,task,action,result,listened,compromise,data,respect,outcome",
    "Describe the disagreement fairly|How you reached a decision|Result and learning")

# ---------------------------------------------------------------- Data Analyst
D = "Data Analyst"
add(D, "technical", "beginner", "What is the difference between a mean, median and mode, and when would you use each?",
    "average,outliers,skewed,distribution,central tendency,median",
    "Define each|Note outliers affect the mean|Choose by the data")
add(D, "technical", "beginner", "Explain the difference between INNER JOIN and LEFT JOIN.",
    "matching rows,null,all rows,left table,right table,sql",
    "Describe each join|Show what happens to unmatched rows|Give an example")
add(D, "technical", "intermediate", "How do you clean a messy dataset before analysis?",
    "missing values,duplicates,outliers,types,validation,standardize,documentation",
    "Profile the data|Fix or document issues|Validate the result")
add(D, "technical", "intermediate", "How would you decide which chart to use for a given dataset?",
    "audience,trend,comparison,distribution,relationship,line,bar,scatter,clarity",
    "Start with the question|Match chart to data type|Keep it simple and labeled")
add(D, "technical", "advanced", "How would you design and evaluate an A/B test?",
    "hypothesis,sample size,randomization,metric,significance,p-value,confidence,bias",
    "Define hypothesis and metric|Size and randomize|Interpret significance carefully")
add(D, "coding", "intermediate", "Write or describe a SQL query to find the top five customers by total spend.",
    "select,sum,group by,order by,limit,join,aggregate",
    "Join and aggregate|Group by customer|Order and limit")
add(D, "hr", "beginner", "Why are you interested in a career in data analysis?",
    "curiosity,data,insights,decisions,tools,learn",
    "Motivation|Skills and tools|Goals")
add(D, "behavioral", "intermediate", "Describe a time your analysis changed a decision.",
    "situation,task,action,result,insight,stakeholder,impact,metric",
    "Describe the question|Your analysis|The decision and measurable impact")

# ---------------------------------------------------------------- General / any role
G = "General"
add(G, "hr", "beginner", "Tell me about yourself.",
    "background,education,experience,skills,achievement,goal,role",
    "Present: who you are now|Past: relevant experience|Future: why this role")
add(G, "hr", "beginner", "Why do you want to work for our company?",
    "research,mission,values,product,contribute,growth,culture",
    "Show company research|Connect to your skills|State what you hope to contribute")
add(G, "hr", "beginner", "What are your greatest strengths?",
    "strength,example,evidence,impact,relevant,skill",
    "Name two relevant strengths|Support each with an example|Link them to the role")
add(G, "hr", "beginner", "What is your biggest weakness?",
    "honest,improving,steps,progress,self-aware,example",
    "Choose a real, non-critical weakness|Show steps you are taking|Show progress")
add(G, "hr", "intermediate", "Where do you see yourself in five years?",
    "goals,growth,learn,contribute,leadership,realistic",
    "Realistic direction|Skills you want to build|Link to the company")
add(G, "hr", "intermediate", "Why should we hire you over other candidates?",
    "skills,value,results,fit,evidence,motivation",
    "Match your skills to the need|Give evidence|Show enthusiasm")
add(G, "hr", "intermediate", "What are your salary expectations?",
    "research,range,market,flexible,value,total package",
    "Research the range|Give a range, not a number|Stay open to discussion")
add(G, "hr", "beginner", "Do you have any questions for us?",
    "team,expectations,growth,culture,success,onboarding",
    "Ask about the role and team|Ask what success looks like|Show genuine curiosity")
add(G, "behavioral", "beginner", "Tell me about a time you worked successfully in a team.",
    "situation,task,action,result,collaboration,role,communication,outcome",
    "Context and team goal|Your specific contribution|The result")
add(G, "behavioral", "beginner", "Describe a time you made a mistake and what you learned from it.",
    "situation,task,action,result,responsibility,fixed,learned,prevent",
    "Own the mistake|Explain the fix|Describe what changed afterwards")
add(G, "behavioral", "intermediate", "Tell me about a time you had to meet a tight deadline.",
    "situation,task,action,result,prioritized,planning,communicated,delivered",
    "Explain the pressure|Prioritization actions|Outcome")
add(G, "behavioral", "intermediate", "Describe a time you handled conflict at work or university.",
    "situation,task,action,result,listened,calm,resolution,respect",
    "Describe the conflict neutrally|Your approach|Resolution and learning")
add(G, "behavioral", "intermediate", "Give an example of when you showed leadership.",
    "situation,task,action,result,initiative,motivated,delegated,outcome",
    "Context|What you did to lead|Result for the team")
add(G, "behavioral", "advanced", "Tell me about a time you failed to reach a goal. How did you respond?",
    "situation,task,action,result,responsibility,analysis,recovery,lesson",
    "Be honest about the failure|Show analysis and recovery|Share the lesson and later success")
add(G, "behavioral", "advanced", "Describe a situation where you had to influence someone without formal authority.",
    "situation,task,action,result,evidence,listening,persuade,trust,outcome",
    "Context|How you built the case|Outcome")
add(G, "general", "beginner", "How do you keep learning and stay up to date in your field?",
    "courses,documentation,projects,community,practice,reading,mentor",
    "Concrete sources|A recent example|How you apply it")
add(G, "general", "beginner", "How do you prioritize tasks when everything seems urgent?",
    "urgency,importance,deadline,plan,communicate,trade-off,focus",
    "A prioritization method|Communication with stakeholders|Example")
add(G, "general", "intermediate", "What does good teamwork mean to you?",
    "communication,trust,responsibility,feedback,support,respect,goal",
    "Define teamwork|Behaviors you practice|Example")
add(G, "general", "intermediate", "How do you handle feedback or criticism?",
    "listen,reflect,improve,ask questions,apply,grateful,example",
    "Your attitude|Your process|A concrete example")
add(G, "general", "advanced", "How would you approach joining a project that is already behind schedule?",
    "assess,priorities,communicate,risks,scope,help,plan,realistic",
    "Understand the situation first|Agree priorities|Communicate risks")
add(G, "communication", "beginner", "How would you explain a technical idea to a non-technical person?",
    "analogy,simple,audience,examples,avoid jargon,check understanding,structure",
    "Know the audience|Use analogy and simple words|Check for understanding")
add(G, "communication", "beginner", "How do you make sure your message is understood in a team meeting?",
    "clear,concise,summarize,listen,questions,follow up,written",
    "Prepare a clear point|Invite questions|Follow up in writing")
add(G, "communication", "intermediate", "Describe how you would give difficult feedback to a colleague.",
    "private,specific,respectful,example,impact,solution,listen,follow up",
    "Choose time and place|Be specific and kind|Agree next steps")
add(G, "communication", "intermediate", "How do you handle a misunderstanding with a teammate or client?",
    "listen,clarify,empathy,confirm,written,resolve,calm",
    "Listen first|Clarify facts|Confirm agreement")
add(G, "communication", "advanced", "Tell me about a time you had to present an idea to a skeptical audience.",
    "preparation,evidence,audience,objections,structure,confidence,outcome",
    "Know the objections|Structure with evidence|Result")
add(G, "technical", "beginner", "What is version control and why is Git important for teams?",
    "history,branch,merge,commit,collaboration,conflicts,pull request,rollback",
    "Define version control|Collaboration benefits|Mention branching and review")
add(G, "technical", "intermediate", "How do you approach testing your own code?",
    "unit test,integration,edge cases,automation,coverage,regression,manual",
    "Test types|What to test first|Automation and regression")
add(G, "technical", "intermediate", "How do you debug a problem when you do not know where to start?",
    "reproduce,logs,isolate,hypothesis,breakpoint,search,minimal example,documentation",
    "Reproduce reliably|Narrow down|Fix and verify")
add(G, "technical", "advanced", "What makes code maintainable and how do you review someone else's code?",
    "readability,naming,tests,small functions,consistency,feedback,pull request,documentation",
    "Qualities of maintainable code|Review checklist|Giving kind, specific feedback")

# ---------------------------------------------------------------- Industry specific
add(G, "general", "intermediate", "Why is data security and customer trust especially important in financial services?",
    "regulation,compliance,encryption,fraud,audit,privacy,trust,risk",
    "Name regulatory and trust factors|Give a technical safeguard|Link to your role", "Finance")
add(G, "technical", "advanced", "How would you design a payment flow that is reliable and safe against duplicate charges?",
    "idempotency,transaction,retry,audit trail,encryption,webhook,reconciliation,pci",
    "Idempotency keys|Atomic transactions and audit logs|Reconciliation", "Finance")
add(G, "general", "intermediate", "What challenges come with handling patient data in healthcare software?",
    "privacy,hipaa,consent,encryption,access control,audit,accuracy,safety",
    "Privacy law and consent|Access control and encryption|Safety and accuracy", "Healthcare")
add(G, "behavioral", "intermediate", "Tell me about a time you worked with users or stakeholders who were not technical, such as clinicians or administrators.",
    "situation,task,action,result,listened,requirements,feedback,simple language",
    "Context|How you gathered needs|Outcome", "Healthcare")
add(G, "general", "intermediate", "How would you improve the conversion rate of an online store?",
    "funnel,checkout,speed,search,trust,analytics,a/b test,mobile,recommendations",
    "Find where users drop off|Test improvements|Measure impact", "Retail & E-commerce")
add(G, "technical", "advanced", "How would you handle high traffic during a flash sale?",
    "caching,cdn,queue,inventory,rate limiting,scaling,database,load test",
    "Cache and CDN|Protect inventory consistency|Load test and scale", "Retail & E-commerce")
add(G, "general", "intermediate", "How can technology improve learning outcomes for students?",
    "personalization,feedback,accessibility,engagement,data,teachers,equity",
    "Identify a learner need|Technology that helps|Measure outcomes", "Education")
add(G, "behavioral", "beginner", "Describe a time you explained something difficult to someone new to it.",
    "situation,task,action,result,patient,examples,simple,checked understanding",
    "Context|Your approach|The result", "Education")

QUESTIONS = Q

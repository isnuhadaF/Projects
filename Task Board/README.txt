Bootcamp Task Tracker, three separate pages

  index.html                 students (landing + sign in). Links to nothing else.
  portal-0hh3aj6hry.html     facilitators
  console-9xdyuph1to.html    admin (first login: admin / admin, then you must set a new password)

  styles.css   look and feel (CSS)
  common.js    shared helpers: dates, crypto, database, theme switch
  student.js, facilitator.js, admin.js   one file of logic per page
  start.js     picks the page

To run: put all files in one folder, then in that folder run
  python3 -m http.server 8000
and open http://localhost:8000/index.html
(The files use the browser's crypto, which needs http://localhost or https. Double-clicking the files may fail.)
Opened like this, data is kept only in your browser. It is for trying things out.

To change the hidden addresses: rename the two html files, and update the file name inside admin.js (FAC_ROUTE).

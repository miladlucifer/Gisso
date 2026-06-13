import './style.css';
import { Navbar }       from './components/Navbar.js';
import { CartDrawer }   from './components/CartDrawer.js';
import { setupRevealObserver } from './utils/dom.js';
import { loadHomePage } from './pages/home.js';

// Init core components
Navbar();
CartDrawer();

// Load page content
loadHomePage();

// Init scroll animations after DOM settles
setTimeout(setupRevealObserver, 100);

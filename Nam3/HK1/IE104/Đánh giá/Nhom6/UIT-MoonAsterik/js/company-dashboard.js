// Mobile menu toggle
const mobileToggle = document.getElementById('mobileToggle');
const navbarMenu = document.getElementById('navbarMenu');

if (mobileToggle && navbarMenu) {
	mobileToggle.addEventListener('click', function () {
		this.classList.toggle('active');
		navbarMenu.classList.toggle('active');
	});
}

// Initialize user dropdown
document.addEventListener('DOMContentLoaded', function () {
	loadUserInfo();
	initUserDropdown();
	loadDashboardStats();
});

// Listen for profile updates
window.addEventListener('companyProfileUpdated', function () {
	loadUserInfo();
});

// Check for profile updates periodically
window.addEventListener('focus', function () {
	loadUserInfo();
});

setInterval(function () {
	const lastCheck = localStorage.getItem('companyProfileLastChecked') || '0';
	const lastUpdate = localStorage.getItem('companyProfileLastUpdated') || '0';
	if (lastUpdate > lastCheck) {
		loadUserInfo();
		localStorage.setItem('companyProfileLastChecked', Date.now().toString());
	}
}, 5000);

// Load user info into navbar
function loadUserInfo() {
	const currentUser = JSON.parse(localStorage.getItem('currentUser') || '{}');
	const userId = currentUser.userid || currentUser.userId || currentUser.id;
	const profileKey = `companyProfile_${userId}`;
	const profile = JSON.parse(localStorage.getItem(profileKey) || '{}');

	if (currentUser.username) {
		// Update user name in navbar
		const userNameElement = document.getElementById('userName');
		const dropdownUserName = document.getElementById('dropdownUserName');
		const dropdownUserEmail = document.getElementById('dropdownUserEmail');
		const bannerName = document.getElementById('companyBannerName');

		if (userNameElement) {
			userNameElement.textContent = profile.companyName || currentUser.username;
		}
		if (dropdownUserName) {
			dropdownUserName.textContent =
				profile.companyName || currentUser.username;
		}
		if (dropdownUserEmail) {
			dropdownUserEmail.textContent = currentUser.email;
		}
		if (bannerName) {
			bannerName.textContent = `Welcome back, ${
				profile.companyName || currentUser.username
			}`;
		}

		// Update logo/avatar in navbar and banner
		const navbarAvatar = document.querySelector('.user-dropdown .user-avatar');
		const bannerLogo = document.querySelector('.company-banner-logo');

		if (navbarAvatar && profile.logo) {
			navbarAvatar.innerHTML = `<img src="${profile.logo}" alt="Company Logo" style="width: 100%; height: 100%; object-fit: cover;" onerror="this.parentElement.innerHTML='<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\"><rect x=\"2\" y=\"7\" width=\"20\" height=\"14\" rx=\"2\" ry=\"2\"></rect><path d=\"M16 21V5a2 2 0 00-2-2h-4a2 2 0 00-2 2v16\"></path></svg>';" />`;
		}

		if (bannerLogo && profile.logo) {
			bannerLogo.innerHTML = `<img src="${profile.logo}" alt="Company Logo" style="width: 100%; height: 100%; object-fit: cover;" />`;
		}
	}
}

// Load and update dashboard statistics
function loadDashboardStats() {
	const currentUser = JSON.parse(localStorage.getItem('currentUser') || '{}');
	const userId = currentUser.userid || currentUser.userId || currentUser.id;

	if (!userId) {
		console.warn('No user ID found');
		return;
	}

	// Get company's jobs from localStorage instead of JSON files
	const companyJobsKey = `companyJobs_${userId}`;
	const companyJobs = JSON.parse(localStorage.getItem(companyJobsKey) || '[]');

	// Get company's applications from localStorage
	const applicationsKey = `applications_${userId}`;
	const applications = JSON.parse(localStorage.getItem(applicationsKey) || '[]');

	// Update active jobs count
	const activeJobsElement = document.getElementById('activeJobsCount');
	if (activeJobsElement) {
		activeJobsElement.textContent = companyJobs.length;
	}

	// Update total applicants count
	const totalApplicantsElement = document.getElementById('totalApplicantsCount');
	if (totalApplicantsElement) {
		totalApplicantsElement.textContent = applications.length;
	}

	// Count new applicants (applications in last 7 days)
	const sevenDaysAgo = new Date();
	sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7);
	const newApplicants = applications.filter((app) => {
		const appDate = new Date(app.submittedAt || app.appliedAt);
		return appDate >= sevenDaysAgo;
	}).length;

	const newApplicantsElement = document.getElementById('newApplicantsCount');
	if (newApplicantsElement) {
		newApplicantsElement.textContent = newApplicants;
	}
}

// Initialize user dropdown toggle
function initUserDropdown() {
	const dropdownToggle = document.getElementById('userDropdownToggle');
	const dropdown = dropdownToggle?.closest('.user-dropdown');

	if (!dropdownToggle || !dropdown) return;

	dropdownToggle.addEventListener('click', function (e) {
		e.stopPropagation();
		dropdown.classList.toggle('active');
	});

	// Close dropdown when clicking outside
	document.addEventListener('click', function (e) {
		if (!dropdown.contains(e.target)) {
			dropdown.classList.remove('active');
		}
	});

	// Close dropdown when clicking menu items
	const dropdownItems = dropdown.querySelectorAll('.dropdown-item');
	dropdownItems.forEach((item) => {
		item.addEventListener('click', function () {
			if (!this.onclick || this.onclick.toString().indexOf('logout') === -1) {
				dropdown.classList.remove('active');
			}
		});
	});
}

// Logout function
function logout() {
	localStorage.removeItem('currentUser');
	localStorage.removeItem('isLoggedIn');
	window.location.href = '../../index.html';
}

// Update applicant status
function updateApplicantStatus(applicantId, companyId, newStatus) {
	try {
		// Get existing applications
		const applicationsKey = `applications_${companyId}`;
		const applications = JSON.parse(
			localStorage.getItem(applicationsKey) || '[]'
		);

		// Find and update the applicant
		const applicantIndex = applications.findIndex(
			(app) => app.applicantId === applicantId
		);
		if (applicantIndex !== -1) {
			applications[applicantIndex].status = newStatus;
			localStorage.setItem(applicationsKey, JSON.stringify(applications));

			// Also update in student's applications
			const studentId = applications[applicantIndex].studentId;
			const studentAppsKey = `studentApplications_${studentId}`;
			const studentApps = JSON.parse(
				localStorage.getItem(studentAppsKey) || '[]'
			);
			const studentAppIndex = studentApps.findIndex(
				(app) => app.applicantId === applicantId
			);
			if (studentAppIndex !== -1) {
				studentApps[studentAppIndex].status = newStatus;
				localStorage.setItem(studentAppsKey, JSON.stringify(studentApps));
			}

			console.log('Applicant status updated:', applicantId, newStatus);
			return true;
		}

		return false;
	} catch (error) {
		console.error('Error updating applicant status:', error);
		return false;
	}
}

// Close modal when clicking outside
window.onclick = function (event) {
	const postModal = document.getElementById('postJobModal');
	const editModal = document.getElementById('editJobModal');

	if (event.target === postModal) {
		closePostJobModal();
	}

	if (event.target === editModal) {
		closeEditJobModal();
	}
};

// Load Company Dashboard Data
async function loadCompanyDashboard() {
	try {
		// Get current user
		const currentUser = JSON.parse(localStorage.getItem('currentUser') || '{}');
		const companyId =
			currentUser.userid || currentUser.userId || currentUser.id;

		if (!companyId) {
			console.warn('No company logged in');
			return;
		}

		console.log('Loading dashboard for company:', companyId);

		// Get company's jobs from localStorage
		const companyJobsKey = `companyJobs_${companyId}`;
		const companyJobs = JSON.parse(
			localStorage.getItem(companyJobsKey) || '[]'
		);

		console.log('Company jobs loaded:', companyJobs.length);

		// Get recent applicants from localStorage (applications created from jobs.js)
		const applicationsKey = `applications_${companyId}`;
		const applications = JSON.parse(
			localStorage.getItem(applicationsKey) || '[]'
		);

		console.log('Applications for this company:', applications.length);

		// Update stats
		const activeJobsCount = companyJobs.length; // All posted jobs are considered active
		const activeJobsElement = document.getElementById('activeJobsCount');
		if (activeJobsElement) {
			activeJobsElement.textContent = activeJobsCount;
		}

		// Update total applicants count
		const totalApplicantsCount = applications.length;
		const totalApplicantsElement = document.getElementById('totalApplicantsCount');
		if (totalApplicantsElement) {
			totalApplicantsElement.textContent = totalApplicantsCount;
		}

		// Update new applicants count (last 7 days)
		const newApplicantsCount = applications.filter((app) => {
			const submittedDate = new Date(app.submittedAt || app.appliedAt);
			const daysSince = Math.floor(
				(new Date() - submittedDate) / (1000 * 60 * 60 * 24)
			);
			return daysSince <= 7;
		}).length;
		const newApplicantsElement = document.getElementById('newApplicantsCount');
		if (newApplicantsElement) {
			newApplicantsElement.textContent = newApplicantsCount;
		}

    // Display jobs (limit to 10 most recent)
    const recentJobs = companyJobs
      .sort((a, b) => new Date(b.postedAt || b.createdAt) - new Date(a.postedAt || a.createdAt))
      .slice(0, 10);

    const activeJobsContainer = document.getElementById('active-jobs');
    if (!activeJobsContainer) {
      console.error('Active jobs container not found');
      return;
    }

    if (recentJobs.length === 0) {
      activeJobsContainer.innerHTML = `
        <div style="text-align: center; padding: 3rem 1rem; color: #999;">
          <svg style="width: 64px; height: 64px; margin-bottom: 1rem; opacity: 0.3;" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="2" y="7" width="20" height="14" rx="2" ry="2"></rect>
            <path d="M16 21V5a2 2 0 00-2-2h-4a2 2 0 00-2 2v16"></path>
          </svg>
          <p style="font-size: 1.1rem; margin: 0;">No jobs posted yet</p>
          <p style="font-size: 0.9rem; margin: 0.5rem 0 0 0;">Click "Post New Job" to create your first job listing</p>
        </div>
      `;
    } else {
      activeJobsContainer.innerHTML = recentJobs
        .map((job) => {
          // Count applicants for this job
          const applicants = applications.filter((app) => app.jobId == job.id);
          const newApplicants = applicants.filter((app) => {
            const submittedDate = new Date(app.submittedAt || app.appliedAt);
            const daysSince = Math.floor(
              (new Date() - submittedDate) / (1000 * 60 * 60 * 24)
            );
            return daysSince <= 7;
          });

          const daysAgo = Math.floor(
            (new Date() - new Date(job.postedAt || job.createdAt)) / (1000 * 60 * 60 * 24)
          );
          const postedText =
            daysAgo === 0
              ? 'today'
              : daysAgo === 1
              ? '1 day ago'
              : daysAgo < 7
              ? `${daysAgo} days ago`
              : `${Math.floor(daysAgo / 7)} week${
                  Math.floor(daysAgo / 7) > 1 ? 's' : ''
                } ago`;

          // Mock views (in production would be tracked)
          const views = Math.floor(Math.random() * 300) + 100;
          
          // Get job location - handle both object and string formats
          let locationText = 'Location not specified';
          if (job.location) {
            if (typeof job.location === 'object' && job.location.city) {
              locationText = job.location.city;
            } else if (typeof job.location === 'string') {
              locationText = job.location;
            }
          }

          return `
          <div style="border: 1px solid #ECEFF1; padding: 1.5rem; border-radius: 8px; margin-bottom: 1rem;">
            <div style="display: flex; justify-content: space-between; margin-bottom: 1rem;">
              <div>
                <h4 style="color: #263238; margin: 0 0 0.25rem 0;">${job.title || 'Untitled Job'}</h4>
                <p style="color: #78909C; margin: 0; font-size: 0.875rem;">${job.category || 'Position'} • ${locationText}</p>
                <p style="color: #78909C; margin: 0.25rem 0 0 0; font-size: 0.875rem;">Posted ${postedText}</p>
              </div>
              ${
                newApplicants.length > 0
                  ? `<span style="background: #00bcd4; color: white; padding: 0.25rem 0.75rem; border-radius: 4px; font-size: 0.75rem; font-weight: 600;">${newApplicants.length} New</span>`
                  : ''
              }
            </div>
            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin-bottom: 1rem;">
              <div>
                <p style="color: #78909C; margin: 0; font-size: 0.875rem;">Applicants</p>
                <p style="color: #263238; margin: 0; font-weight: 600;">${applicants.length}</p>
              </div>
              <div>
                <p style="color: #78909C; margin: 0; font-size: 0.875rem;">Views</p>
                <p style="color: #263238; margin: 0; font-weight: 600;">${views}</p>
              </div>
              <div>
                <p style="color: #78909C; margin: 0; font-size: 0.875rem;">Status</p>
                <span style="background: #E8F5E9; color: #388E3C; padding: 0.25rem 0.75rem; border-radius: 4px; font-size: 0.75rem; font-weight: 600;">Active</span>
              </div>
            </div>
            <div style="display: flex; gap: 0.5rem;">
              <button onclick="window.location.href='company-applicants.html'" style="flex: 1; padding: 0.5rem 1rem; border: 1px solid #00bcd4; background: white; color: #00bcd4; border-radius: 4px; cursor: pointer;">View Applicants</button>
              <button onclick="openEditJobModal('${job.id}')" style="flex: 1; padding: 0.5rem 1rem; border: 1px solid #00bcd4; background: white; color: #00bcd4; border-radius: 4px; cursor: pointer;">Edit Job</button>
            </div>
          </div>
        `;
        })
        .join('');
    }
    
    // Get recent applicants (first 5 most recent)
		const recentApps = applications
			.sort((a, b) => new Date(b.submittedAt || b.appliedAt) - new Date(a.submittedAt || a.appliedAt))
			.slice(0, 5);

		const recentApplicantsContainer = document.getElementById('recent-applicants');
		if (!recentApplicantsContainer) {
			console.error('Recent applicants container not found');
			return;
		}

		if (recentApps.length === 0) {
			recentApplicantsContainer.innerHTML = `
        <div style="text-align: center; padding: 2rem 1rem; color: #999;">
          <p style="font-size: 0.9rem; margin: 0;">No applicants yet</p>
        </div>
      `;
		} else {
			recentApplicantsContainer.innerHTML = recentApps
				.map((app) => {
					const appliedDate = new Date(app.submittedAt || app.appliedAt);
					const hoursAgo = Math.floor(
						(new Date() - appliedDate) / (1000 * 60 * 60)
					);
					const timeText =
						hoursAgo < 1
							? 'just now'
							: hoursAgo < 24
							? `${hoursAgo} hour${hoursAgo > 1 ? 's' : ''} ago`
							: `${Math.floor(hoursAgo / 24)} day${
									Math.floor(hoursAgo / 24) > 1 ? 's' : ''
							  } ago`;

					// Status badge configuration
					const statusConfig = {
						pending: { bg: '#FFF3E0', color: '#F57C00', text: 'Under Review' },
						submitted: { bg: '#FFF3E0', color: '#F57C00', text: 'Under Review' },
						Pending: { bg: '#FFF3E0', color: '#F57C00', text: 'Under Review' },
						Reviewing: { bg: '#E3F2FD', color: '#1976D2', text: 'Reviewing' },
						Interview: { bg: '#E8F5E9', color: '#388E3C', text: 'Interview' },
						Rejected: { bg: '#FFEBEE', color: '#C62828', text: 'Rejected' },
						Accepted: { bg: '#E8F5E9', color: '#388E3C', text: 'Accepted' },
					};

					const statusInfo =
						statusConfig[app.status] || statusConfig['Pending'];
						
					// Get job title from the job data
					const job = companyJobs.find(j => j.id == app.jobId);
					const jobTitle = job ? job.title : (app.jobTitle || 'Unknown Job');

					// Safely get application ID
					const appIdDisplay = (app.applicationId || app.applicantId || 'N/A').toString().slice(-4);

					return `
          <div style="padding: 1rem; border: 1px solid #ECEFF1; border-radius: 8px; margin-bottom: 1rem;">
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 0.5rem;">
              <h4 style="color: #263238; margin: 0; font-size: 1rem;">Applicant #${appIdDisplay}</h4>
              <span style="background: ${statusInfo.bg}; color: ${statusInfo.color}; padding: 0.25rem 0.75rem; border-radius: 4px; font-size: 0.75rem; font-weight: 600;">${statusInfo.text}</span>
            </div>
            <p style="color: #78909C; margin: 0 0 0.5rem 0; font-size: 0.875rem;"><strong>${jobTitle}</strong></p>
            <p style="color: #78909C; margin: 0; font-size: 0.75rem;">Applied ${timeText}</p>
          </div>
        `;
				})
				.join('');
		}
	} catch (error) {
		console.error('Error loading company dashboard:', error);
	}
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
	console.log('Company dashboard loaded');

	// Check if company is logged in
	const currentUser = JSON.parse(localStorage.getItem('currentUser') || '{}');
	const isLoggedIn = localStorage.getItem('isLoggedIn') === 'true';

	if (!isLoggedIn || !currentUser.userid) {
		console.warn('Company not logged in, redirecting to login page');
		window.location.href = '../../index.html';
		return;
	}

	// Check if this is a company account
	if (currentUser.accountType !== 'company') {
		console.warn('Not a company account, redirecting');
		window.location.href = '../../index.html';
		return;
	}

	console.log('Current logged in company:', currentUser);

	// Load dashboard data
	setTimeout(() => {
		loadCompanyDashboard();
	}, 100);
});

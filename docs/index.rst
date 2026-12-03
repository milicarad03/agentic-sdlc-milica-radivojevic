Mars Rover Kata Documentation
=============================

Run and verify the Mars Rover command-line simulator, then explore its
architecture, requirements, and delivery evidence.

.. toctree::
   :maxdepth: 2
   :caption: Overview

   project-overview
   verification

.. toctree::
   :maxdepth: 2
   :caption: Architecture

   architecture/01-introduction-and-goals
   architecture/02-constraints
   architecture/03-context-and-scope
   architecture/04-solution-strategy
   architecture/05-building-block-view
   architecture/06-runtime-view
   architecture/07-deployment-view
   architecture/08-cross-cutting-concepts
   architecture/09-architecture-decisions
   architecture/10-quality-requirements
   architecture/11-risks-and-technical-debts
   architecture/12-glossary

.. toctree::
   :maxdepth: 2
   :caption: User Stories

   user-stories/README
   user-stories/mission-management
   user-stories/rover

To build this site locally on Linux, activate a Python 3.12 virtual environment
with pip and make available. From the repository root, run
``pip install -r docs/requirements.txt`` and then ``cd docs && make html``.
Open ``_build/html/index.html`` from the documentation directory to preview it.

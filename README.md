# Osiris Ortiz — IT Portfolio

Public, privacy-reviewed portfolio source.

Selected professional and independent projects in IT operations, systems administration, network reliability, endpoint management and automation.

## Development

1. Create a feature branch from `main`.
2. Edit the static HTML.
3. Run `python3 -m unittest discover -s scripts -p 'test_*.py'` and `python3 scripts/validate.py`.
4. Preview locally with `python3 -m http.server 8000 --bind 127.0.0.1`.
5. Push the branch and open a pull request.
6. Review the preview, changes and CI results before merging.

## Production

GitHub Pages publishes from `main`. The custom domain is configured only after preview validation. Feature branches do not deploy. Configure a required CI status check on main before treating validation as an enforced merge gate. Check the Pages deployment and HTTPS after each approved merge. To roll back, revert the offending commit through a new pull request.

## Privacy

Publish only approved project summaries and synthetic examples. Never commit private network details, credentials, private repository URLs, employer records or personal collections. Automated checks catch some common mistakes, not every privacy risk; review the full diff before pushing to this public repository.

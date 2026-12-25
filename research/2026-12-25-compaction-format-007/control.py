"""Added after CMH3's results were seen (not preregistered): CMH's tool-call form, own only, on gpt-oss-20b, as the control P4 lacked."""
import run
from run import cmh, _jobs
cmh.jobs = lambda form: [j for j in _jobs("act") if j[4]["version"] == "own"]
if __name__ == "__main__": cmh.run("label")

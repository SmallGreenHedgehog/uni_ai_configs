# review

Iterations:
a review runs in several iterations; work with the comments of the current iteration
a comment resolved earlier or already answered with a fix is not processed again
consider a comment open when its thread is not resolved and the code lacks the requested change

Comment Verification:
read every open review comment in the pull request
check the comment against the current state of the changed code and established best practice
consult official documentation and best practice sources when the correctness of a comment is unclear
a comment is valid when it reports a real defect, a real risk or a clear improvement
a comment is not valid when the current code is already correct or the proposal makes it worse

Fixed:
fix a valid comment in the same branch
reply inside the comment thread with Fixed and a description of how the comment was addressed
name the commit that contains the fix

Rejected:
keep the code unchanged when a comment is not valid
reply inside the comment thread with Rejected and an explanation of why no change is made
base the explanation on the existing code, the project rules or best practice

Replies:
write every reply inside the comment thread it answers
answer each comment once
do not replace replies with a separate summary comment

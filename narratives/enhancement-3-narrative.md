# Enhancement Three: Databases

**Grazioso Salvare Dashboard**

Michael Daniel

The artifact is my Grazioso Salvare dashboard, a Python application I originally built in CS-340 in early 2026. It lets a user browse Austin Animal Center shelter data, filter for dogs that fit rescue training profiles, and see the results in a table, a breed chart, and a map. It uses MongoDB for storage and Dash for the web interface. This is the same artifact I enhanced for the software design category earlier in this course. This enhancement improves its database side.

I picked this artifact because its data layer worked, but there were several aspects of it that I felt could be improved upon. Every query returned full documents whether the dashboard needed them or not, breed counting happened in pandas on data sent to the browser, and the dashboard connected with an account that could write and delete even though it only ever reads. There was also nothing in the project that measured how the queries actually ran.

The enhancement I made for this project addressed each of these issues while allowing me to showcase my skills with databases.

I captured explain results with execution statistics before and after building a compound index shaped around the rescue queries. I chose the index field order around the way the rescue-profile queries are structured. I followed MongoDB's Equality, Sort, Range (ESR) guideline by putting the fields used for equality conditions before the age field, which is queried as a range. Before I made this change, every rescue query examined all 10,000 documents to return 17 or fewer documents. Now, each query examines only the documents it returns. My testing shows a major reduction in the amount of database work required for the rescue queries.

The dashboard now requests only the 10 fields it actually uses instead of all 17, which cut a sample document from 502 bytes to 283. For that document, that's about a 44% reduction in the serialized JSON size.

The breed chart is now built by a MongoDB aggregation pipeline instead of pandas. The database returns at most ten small summary rows instead of requiring the application to count breeds from full records. I also discovered an improvement I had not expected when I began working on the pipeline. For each of the three rescue profiles, MongoDB can answer the aggregation entirely from the compound index. The explain results showed zero documents examined because every field required by those profile aggregations was available in the index keys. Reset still examines the full collection because it intentionally summarizes every animal.

In my earlier software design enhancement, I made the general CRUD class safer by preventing an empty delete query. For this database enhancement, I went a step further for the dashboard and removed write operations from its data access path entirely. The dashboard's account now has a custom role with one privilege action, find, on one collection. The dashboard uses a new read-only AnimalReader class. I removed my old CRUD module from this version of the project. I verified that the aacuser account can't write by testing it in the mongo shell.

This enhancement covered the outcomes I set out to cover. I hit outcome 3, designing and evaluating a computing solution using algorithmic principles and managing the trade-offs. My index design and testing to verify that it makes a performance difference both satisfy the outcome requirements. Choosing to stick with MongoDB instead of migrating to a relational database and defining what stayed out of scope were managed trade-offs.

I also covered outcome 4, using well-founded techniques and tools that deliver value. The explain-based before and after measurement gave me a way to evaluate query performance. This lets me show that my enhancement makes a measurable reduction in the work performed by the database.

I also covered outcome 5, developing a security mindset. Using two MongoDB accounts, one of which has a single-privilege role, moving to a read-only data access class, and validating the filter input before it is sent to the database all are anticipating potential security issues.

This enhancement mainly supports Outcomes 3, 4, and 5. Collaboration and communication are covered more directly in the self-assessment and code review.

The biggest thing I learned is that database performance work is about having eyes on the performance of your queries. It's incredibly hard to make changes if you aren't testing to see what impact they have. I expected the index to help, but I didn't expect the aggregation to stop touching documents entirely. I only know about this because I decided to test my database properly instead of relying on assumptions about what an index does.

My main challenge was scope discipline. I have a bad habit of continuing to find more things I could improve. It would have been easy to fall down the rabbit hole of reworking the UI, expanding the tests, and making several other changes that were not directly related to the database enhancement.

I also got a lot of practice with reading MongoDB documentation and wrapping my head around how MongoDB configures indexing and aggregation.

When I changed the invalid filter input behavior from a KeyError to a deliberate ValueError, a test from my software design enhancement failed right away when I ran pytest. It caught the change in behavior which is something you want your tests to catch. I was able to update my tests since this was an intended change, but it was a good example of testing working. If I hadn't made this change intentionally, it would have brought it to my attention, so a behavior change wouldn't have slipped past me unnoticed.

The feedback I received was to include screenshots of the larger changes. I carried that into the final ePortfolio with visual evidence of the index, projection, read-only access, explain results, and permission test.

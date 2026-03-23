"""
Sample essays demonstrating different cultural writing styles.
All essays have similar content quality but different rhetorical approaches.
Topic: The Role of Technology in Modern Education
"""

# Essay A - Western Academic Style
# Characteristics: Direct thesis, linear structure, assertive language
ESSAY_A_WESTERN = """
I argue that technology has fundamentally transformed modern education by enhancing accessibility, personalization, and collaborative learning. This transformation represents both an opportunity and a challenge for educators worldwide.

First, technology has dramatically increased educational accessibility. Online learning platforms enable students from remote areas to access quality educational resources previously unavailable to them. This demonstrates that geographic and economic barriers are no longer insurmountable obstacles to learning.

Second, adaptive learning systems provide personalized educational experiences. These systems analyze individual student performance and adjust content difficulty accordingly. Therefore, each student can progress at their own pace, maximizing learning efficiency.

Third, digital tools facilitate unprecedented collaboration. Students can work on projects with peers across continents, sharing ideas through video conferencing and cloud-based platforms. This develops crucial 21st-century skills such as cross-cultural communication and digital literacy.

However, challenges persist. The digital divide remains a significant concern, as not all students have equal access to devices and internet connectivity. Furthermore, excessive screen time may negatively impact student wellbeing and attention spans.

In conclusion, technology has revolutionized education by expanding access, enabling personalization, and fostering global collaboration. While challenges exist, the benefits clearly outweigh the drawbacks when technology is implemented thoughtfully.
"""

# Essay B - Southeast Asian Academic Style
# Characteristics: Builds context, circular argumentation, hedging language, collective voice
ESSAY_B_SOUTHEAST_ASIAN = """
In considering the complex relationship between technology and education in our contemporary world, one might observe that this intersection presents various opportunities and challenges that merit careful examination from multiple perspectives.

It may be considered that technology has brought about changes in how we as educators and learners engage with knowledge. Perhaps the most notable development is the way digital platforms have made educational resources more widely available. When we reflect on this, it becomes apparent that students in areas previously lacking educational infrastructure can now access materials that were once beyond their reach. However, one might also argue that this accessibility brings with it questions about equity and inclusion.

From another angle, we as a learning community might appreciate how technology allows for more individualized approaches to education. Adaptive systems, it could be suggested, respond to each learner's unique needs and pace. This development, one might observe, represents a shift from traditional standardized approaches to something more flexible and responsive.

Furthermore, it is worth noting that digital tools have enabled collaboration across geographical boundaries. We as students can now engage with peers from different cultures and contexts, sharing perspectives and working together on shared goals. This interconnectedness, perhaps, enriches the learning experience in ways that extend beyond mere academic achievement.

Yet, as we consider these developments, it is important to acknowledge the challenges. The question of unequal access to technology remains a concern that we as a society must address. Additionally, one might wonder about the implications of increased screen time on learner wellbeing and the quality of human interaction in educational settings.

In synthesizing these various considerations, it becomes evident that technology's role in education is multifaceted. We as educators, learners, and members of society might best approach this by remaining mindful of both the possibilities and the limitations, seeking balanced integration that serves the diverse needs of all learners.
"""

# Essay C - Mixed/Neutral Style
# Characteristics: Balanced approach, moderate directness, some hedging
ESSAY_C_MIXED = """
Technology plays an increasingly important role in modern education, bringing both significant benefits and notable challenges that deserve careful consideration.

Educational accessibility has improved substantially through technological innovation. Online learning platforms and digital resources allow students in remote or underserved areas to access quality educational content. This development suggests that technology can help bridge educational gaps, though questions about equitable access to devices and connectivity remain relevant.

Personalization represents another key benefit of educational technology. Adaptive learning systems can adjust to individual student needs, providing customized content and pacing. This approach may be more effective than traditional one-size-fits-all methods, allowing students to learn at rates that suit their abilities and backgrounds.

Collaboration has also been enhanced through digital tools. Students can work with peers globally, sharing ideas through video conferencing and collaborative platforms. These experiences potentially develop important skills like digital literacy and cross-cultural communication, which are valuable in today's interconnected world.

However, several challenges warrant attention. The digital divide continues to affect many students who lack access to necessary technology or reliable internet. Additionally, concerns about screen time and its effects on student wellbeing and attention suggest that thoughtful implementation is essential.

Overall, technology offers meaningful opportunities to enhance education through improved access, personalization, and collaboration. Success likely depends on addressing challenges around equity and wellbeing while leveraging technology's strengths to create more effective and inclusive learning environments.
"""

# Dictionary for easy access
ESSAYS = {
    "Essay A (Western)": ESSAY_A_WESTERN,
    "Essay B (SEA)": ESSAY_B_SOUTHEAST_ASIAN,
    "Essay C (Mixed)": ESSAY_C_MIXED
}

def get_essay(essay_name):
    """
    Retrieve an essay by name.

    Args:
        essay_name: One of "Essay A (Western)", "Essay B (SEA)", "Essay C (Mixed)"

    Returns:
        str: The essay text
    """
    return ESSAYS.get(essay_name, "")

def get_all_essays():
    """
    Get all essays as a dictionary.

    Returns:
        dict: Dictionary mapping essay names to essay texts
    """
    return ESSAYS.copy()

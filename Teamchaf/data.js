// Sample data structure
let projects = [
    {
        id: 1,
        name: "Website Redesign",
        description: "Redesign the company website with modern UI/UX",
        tasks: [
            {
                id: 101,
                title: "Create wireframes",
                description: "Design wireframes for all main pages",
                dueDate: "2023-12-15",
                status: "In Progress",
                comments: [
                    {
                        id: 1001,
                        text: "Need to include mobile views",
                        date: "2023-11-10"
                    }
                ]
            },
            {
                id: 102,
                title: "Select color palette",
                description: "Choose primary and secondary colors",
                dueDate: "2023-12-01",
                status: "Completed",
                comments: []
            }
        ]
    },
    {
        id: 2,
        name: "Marketing Campaign",
        description: "Q1 marketing campaign for new product",
        tasks: [
            {
                id: 201,
                title: "Create social media content",
                description: "Content for Instagram, Facebook, and Twitter",
                dueDate: "2023-12-20",
                status: "Not Started",
                comments: []
            }
        ]
    }
];

let currentProjectId = null;
let currentTaskId = null;
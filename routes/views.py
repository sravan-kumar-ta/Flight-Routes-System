from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import AirportNodeForm
from .models import AirportNode


from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import AirportNodeForm, PathSearchForm
from .models import AirportNode


def build_tree(node):
    if not node:
        return None

    left_child = node.children.filter(position='LEFT').first()
    right_child = node.children.filter(position='RIGHT').first()

    return {
        'node': node,
        'left': build_tree(left_child) if left_child else None,
        'right': build_tree(right_child) if right_child else None,
    }


def get_path_from_root(target_node):
    """
    Returns:
    - path_nodes: list of AirportNode objects from root to target
    - total_distance: sum of distance_from_parent along the path
    """
    path_nodes = []
    total_distance = 0

    current = target_node
    while current:
        path_nodes.append(current)
        if current.distance_from_parent:
            total_distance += current.distance_from_parent
        current = current.parent

    path_nodes.reverse()
    return path_nodes, total_distance


def home(request):
    if request.method == 'POST':
        form = AirportNodeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Airport node added successfully.")
            return redirect('home')
    else:
        form = AirportNodeForm()

    nodes = AirportNode.objects.select_related('parent').all()
    root = AirportNode.objects.filter(position='ROOT').first()
    tree_data = build_tree(root) if root else None

    context = {
        'form': form,
        'nodes': nodes,
        'tree_data': tree_data,
    }

    # AJAX request from navbar
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest' and request.method == 'GET':
        return render(request, 'partials/home_content.html', context)

    return render(request, 'home.html', context)




def path_length_view(request):
    search_form = PathSearchForm()
    result = None

    root = AirportNode.objects.filter(position='ROOT').first()
    tree_data = build_tree(root) if root else None

    if request.method == 'POST':
        search_form = PathSearchForm(request.POST)

        if search_form.is_valid():
            airport_code = search_form.cleaned_data['airport_code']

            try:
                target_node = AirportNode.objects.get(airport_code__iexact=airport_code)

                path_nodes, total_distance = get_path_from_root(target_node)

                result = {
                    'target_node': target_node,
                    'path_nodes': path_nodes,
                    'path_display': " → ".join(node.airport_code for node in path_nodes),
                    'total_distance': total_distance,
                }

            except AirportNode.DoesNotExist:
                search_form.add_error('airport_code', "Airport node not found.")

    context = {
        'search_form': search_form,
        'result': result,
        'tree_data': tree_data,
    }

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest' and request.method == 'GET':
        return render(request, 'partials/path_length_content.html', context)

    return render(request, 'path_length.html', context)


def contact(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'partials/contact_content.html')
    return render(request, 'contact.html')

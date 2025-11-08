<!-- Masthead-->
 <header class="masthead">
            <div class="container h-100">
                <div class="row h-100 align-items-center justify-content-center text-center">
                    <div class="col-lg-10 align-self-center mb-4 page-title">
                    	<h1 class="text-white">Shopping Cart</h1>
                        <hr class="divider my-4 bg-dark" />
                    </div>
                    
                </div>
            </div>
        </header>
	<section class="page-section" id="menu" style="padding-top: 20px;">
    <div class="container">
        <div class="row">
            <!-- Left Table - Items 1-4 -->
            <div class="col-lg-5">
                <div class="card">
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-7"><b>Items</b></div>
                            <div class="col-md-5 text-right"><b>Total</b></div>
                        </div>
                    </div>
                </div>

                <?php
                if(isset($_SESSION['login_user_id'])){
                    $data = "where c.user_id = '".$_SESSION['login_user_id']."' ";  
                }else{
                    $ip = isset($_SERVER['HTTP_CLIENT_IP']) ? $_SERVER['HTTP_CLIENT_IP'] : 
                    (isset($_SERVER['HTTP_X_FORWARDED_FOR']) ? $_SERVER['HTTP_X_FORWARDED_FOR'] 
                    : $_SERVER['REMOTE_ADDR']);
                    $data = "where c.client_ip = '".$ip."' "; 
                }
                $total = 0;
                $get = $conn->query("SELECT *,c.id as cid FROM cart c inner join product_list p on p.id = c.product_id ".$data." LIMIT 4");
                $item_count = 0;

                while($row= $get->fetch_assoc()):
                    $total += ($row['qty'] * $row['price']);
                    $item_count++;
                ?>
                <div class="card cart-item">
                    <div class="card-body">
                        <div class="row align-items-center">
                            <div class="col-md-2 text-center">
                                <a href="admin/ajax.php?action=delete_cart&id=<?php echo $row['cid'] ?>" class="rem_cart btn btn-sm btn-outline-danger" data-id="<?php echo $row['cid'] ?>"><i class="fa fa-trash"></i></a>
                            </div>
                            <div class="col-md-2">
                                <img src="assets/img/<?php echo $row['img_path'] ?>" class="cart-img" alt="">
                            </div>
                            <div class="col-md-3">
                                <p><b><?php echo $row['name'] ?></b></p>
                                <p class='truncate-sm'><small><?php echo $row['description'] ?></small></p>
                                <p><small>
                                    <span class="original-price"><?php echo number_format($row['price'],2) ?></span>
                                    <span class="discounted-price" style="display:none; color: #28a745; font-weight: bold;"><?php echo number_format($row['price']/2,2) ?></span>
                                </small></p>
                            </div>
                            <div class="col-md-3">
                                <div class="input-group input-group-sm">
                                    <div class="input-group-prepend">
                                        <button class="btn btn-outline-secondary qty-minus" type="button" data-id="<?php echo $row['cid'] ?>"><span class="fa fa-minus"></span></button>
                                    </div>
                                    <input type="number" readonly value="<?php echo $row['qty'] ?>" min="1" class="form-control form-control-sm text-center" name="qty" style="max-width: 50px;">
                                    <div class="input-group-prepend">
                                        <button class="btn btn-outline-secondary qty-plus" type="button" data-id="<?php echo $row['cid'] ?>"><span class="fa fa-plus"></span></button>
                                    </div>
                                </div>
                            </div>
                            <div class="col-md-2 text-right">
                                <b>
                                    <span class="item-original-total"><?php echo number_format($row['qty'] * $row['price'],2) ?></span>
                                    <span class="item-discounted-total" style="display:none; color: #28a745; font-weight: bold;"><?php echo number_format(($row['qty'] * $row['price'])/2,2) ?></span>
                                </b>
                            </div>
                        </div>
                    </div>
                </div>
                <?php endwhile; ?>

                <?php
                // Fill empty rows if less than 4 items
                for($i = $item_count; $i < 4; $i++):
                ?>
                <div class="card cart-item empty-item">
                    <div class="card-body" style="background-color: #f8f9fa; opacity: 0.5;">
                        <div class="row align-items-center">
                            <div class="col-md-2 text-center">
                                <i class="fa fa-trash text-muted"></i>
                            </div>
                            <div class="col-md-2">
                                <div class="empty-img-placeholder"></div>
                            </div>
                            <div class="col-md-3">
                                <p><small class="text-muted">Item Name</small></p>
                                <p><small class="text-muted">Description</small></p>
                                <p><small class="text-muted">Price: 0.00</small></p>
                            </div>
                            <div class="col-md-3">
                                <div class="input-group input-group-sm">
                                    <input type="number" readonly value="0" class="form-control form-control-sm text-center text-muted" style="max-width: 50px;">
                                </div>
                            </div>
                            <div class="col-md-2 text-right">
                                <small class="text-muted">0.00</small>
                            </div>
                        </div>
                    </div>
                </div>
                <?php endfor; ?>
            </div>

            <!-- Right Table - Items 5-8 -->
            <div class="col-lg-5">
                <div class="card">
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-7"><b>Items</b></div>
                            <div class="col-md-5 text-right"><b>Total</b></div>
                        </div>
                    </div>
                </div>

                <?php
                $get2 = $conn->query("SELECT *,c.id as cid FROM cart c inner join product_list p on p.id = c.product_id ".$data." LIMIT 4 OFFSET 4");
                $item_count2 = 0;

                while($row= $get2->fetch_assoc()):
                    $total += ($row['qty'] * $row['price']);
                    $item_count2++;
                ?>
                <div class="card cart-item">
                    <div class="card-body">
                        <div class="row align-items-center">
                            <div class="col-md-2 text-center">
                                <a href="admin/ajax.php?action=delete_cart&id=<?php echo $row['cid'] ?>" class="rem_cart btn btn-sm btn-outline-danger" data-id="<?php echo $row['cid'] ?>"><i class="fa fa-trash"></i></a>
                            </div>
                            <div class="col-md-2">
                                <img src="assets/img/<?php echo $row['img_path'] ?>" class="cart-img" alt="">
                            </div>
                            <div class="col-md-3">
                                <p><b><?php echo $row['name'] ?></b></p>
                                <p class='truncate-sm'><small><?php echo $row['description'] ?></small></p>
                                <p><small>
                                    <span class="original-price"><?php echo number_format($row['price'],2) ?></span>
                                    <span class="discounted-price" style="display:none; color: #28a745; font-weight: bold;"><?php echo number_format($row['price']/2,2) ?></span>
                                </small></p>
                            </div>
                            <div class="col-md-3">
                                <div class="input-group input-group-sm">
                                    <div class="input-group-prepend">
                                        <button class="btn btn-outline-secondary qty-minus" type="button" data-id="<?php echo $row['cid'] ?>"><span class="fa fa-minus"></span></button>
                                    </div>
                                    <input type="number" readonly value="<?php echo $row['qty'] ?>" min="1" class="form-control form-control-sm text-center" name="qty" style="max-width: 50px;">
                                    <div class="input-group-prepend">
                                        <button class="btn btn-outline-secondary qty-plus" type="button" data-id="<?php echo $row['cid'] ?>"><span class="fa fa-plus"></span></button>
                                    </div>
                                </div>
                            </div>
                            <div class="col-md-2 text-right">
                                <b>
                                    <span class="item-original-total"><?php echo number_format($row['qty'] * $row['price'],2) ?></span>
                                    <span class="item-discounted-total" style="display:none; color: #28a745; font-weight: bold;"><?php echo number_format(($row['qty'] * $row['price'])/2,2) ?></span>
                                </b>
                            </div>
                        </div>
                    </div>
                </div>
                <?php endwhile; ?>

                <?php
                // Fill empty rows if less than 4 items in second table
                for($i = $item_count2; $i < 4; $i++):
                ?>
                <div class="card cart-item empty-item">
                    <div class="card-body" style="background-color: #f8f9fa; opacity: 0.5;">
                        <div class="row align-items-center">
                            <div class="col-md-2 text-center">
                                <i class="fa fa-trash text-muted"></i>
                            </div>
                            <div class="col-md-2">
                                <div class="empty-img-placeholder"></div>
                            </div>
                            <div class="col-md-3">
                                <p><small class="text-muted">Item Name</small></p>
                                <p><small class="text-muted">Description</small></p>
                                <p><small class="text-muted">Price: 0.00</small></p>
                            </div>
                            <div class="col-md-3">
                                <div class="input-group input-group-sm">
                                    <input type="number" readonly value="0" class="form-control form-control-sm text-center text-muted" style="max-width: 50px;">
                                </div>
                            </div>
                            <div class="col-md-2 text-right">
                                <small class="text-muted">0.00</small>
                            </div>
                        </div>
                    </div>
                </div>
                <?php endfor; ?>
            </div>

            <!-- Calculation Container (Narrower) -->
            <div class="col-lg-2">
                <div class="sticky">
                    <div class="card">
                        <div class="card-body">
                            <!-- Late Evening Hours Checkbox -->
                            <div class="form-check mb-2">
                                <input class="form-check-input" type="checkbox" id="lateEveningDiscount">
                                <label class="form-check-label" for="lateEveningDiscount">
                                    <small><b>Late Evening (50% OFF)</b></small>
                                </label>
                            </div>
                            <hr>
                            <p><small>Subtotal</small></p>
                            <p class="text-right">
                                <b>
                                    <span id="total-original"><?php echo number_format($total,2) ?></span>
                                    <span id="total-discounted" style="display:none; color: #28a745; font-weight: bold;"><?php echo number_format($total/2,2) ?></span>
                                </b>
                            </p>
                            <!-- SST Section -->
                            <div id="sst-section" style="display:none;">
                                <hr>
                                <p><small>SST (6%)</small></p>
                                <p class="text-right">
                                    <b>
                                        <span id="sst-amount">0.00</span>
                                    </b>
                                </p>
                                <hr>
                                <p><small><b>Grand Total</b></small></p>
                                <p class="text-right">
                                    <b style="font-size: 1.1em; color: #28a745;">
                                        <span id="grand-total">0.00</span>
                                    </b>
                                </p>
                            </div>
                            <hr>
                            <div class="text-center">
                                <button class="btn btn-block btn-outline-dark btn-sm" type="button" id="calculateBill">Calculate Bill</button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</section>
    <style>
    	.card p {
    		margin: unset
    	}
    	.card img{
		    max-width: calc(100%);
		    max-height: calc(59%);
    	}
		/* Cart item images - 1:1 square */
		.cart-item img{
		width: 200px;
		height: 150px;
		object-fit: cover;
		border-radius: 5px;
		}
		/* Empty item placeholder */
		.empty-img-placeholder {
			width: 200px;
			height: 150px;
			background-color: #dee2e6;
			border-radius: 5px;
		}
    	div.sticky {
		  position: -webkit-sticky; /* Safari */
		  position: sticky;
		  top: 4.7em;
		  z-index: 10;
		  background: white
		}
		.rem_cart{
		   position: absolute;
    	   left: 0;
		}
        /* Strikethrough style for original prices */
        .price-strikethrough {
            text-decoration: line-through;
            color: #dc3545 !important;
            margin-right: 10px;
        }
		/* Reduce cart item row heights */
		.cart-item .card-body {
			padding: 10px !important;
		}

		.cart-item .col-md-4 {
			padding-top: 5px !important;
			padding-bottom: 5px !important;
		}

		.cart-item p {
			margin-bottom: 3px !important;
			line-height: 1.2 !important;
		}

		.cart-item .input-group {
			margin-bottom: 5px !important;
		}

		.cart-item {
			margin-bottom: 8px !important;
		}
		.cart-item.card {
			margin-bottom: 0 !important;
			border-radius: 0 !important;
		}

		.cart-item:not(:last-child) {
			border-bottom: 1px solid #dee2e6 !important;
		}
		.cart-item .card-body {
			padding: 8px !important;
		}

		.cart-item p {
			margin-bottom: 2px !important;
			line-height: 1.2 !important;
		}

		.cart-item.card {
			margin-bottom: 0 !important;
			border-radius: 0 !important;
		}

		.cart-item:not(:last-child) {
			border-bottom: 1px solid #dee2e6 !important;
		}

		/* Truncate description */
		.truncate-sm {
			overflow: hidden;
			text-overflow: ellipsis;
			white-space: nowrap;
			max-width: 100%;
		}

		/* Smaller quantity controls */
		.input-group-sm .form-control {
			font-size: 0.875rem;
			padding: 0.25rem 0.5rem;
		}
		
		
    </style>
    <script>
        
        $('.view_prod').click(function(){
            uni_modal_right('Product','view_prod.php?id='+$(this).attr('data-id'))
        })
        
        $('.qty-minus').click(function(){
            var qty = $(this).parent().siblings('input[name="qty"]').val();
            if(qty == 1){
                return false;
            }else{
                $(this).parent().siblings('input[name="qty"]').val(parseInt(qty) -1);
                update_qty(parseInt(qty) -1,$(this).attr('data-id'))
            }
        })
        
        $('.qty-plus').click(function(){
            var qty = $(this).parent().siblings('input[name="qty"]').val();
            $(this).parent().siblings('input[name="qty"]').val(parseInt(qty) +1);
            update_qty(parseInt(qty) +1,$(this).attr('data-id'))
        })
        
        function update_qty(qty,id){
            start_load()
            $.ajax({
                url:'admin/ajax.php?action=update_cart_qty',
                method:"POST",
                data:{id:id,qty},
                success:function(resp){
                    if(resp == 1){
                        load_cart()
                        setTimeout(function(){
                            location.reload()
                        }, 500)
                    }
                }
            })
        }
        
        // Calculate Bill with 6% SST
		$('#calculateBill').click(function(){
			// Get current subtotal (check if discount is applied)
			var subtotal;
			if($('#lateEveningDiscount').is(':checked')){
				// Use discounted total
				subtotal = parseFloat($('#total-discounted').text().replace(/,/g, ''));
			} else {
				// Use original total
				subtotal = parseFloat($('#total-original').text().replace(/,/g, ''));
			}
			
			// Calculate 6% SST
			var sst = subtotal * 0.06;
			var grandTotal = subtotal + sst;
			
			// Display SST section
			$('#sst-section').slideDown();
			
			// Update values with formatting
			$('#sst-amount').text(sst.toFixed(2));
			$('#grand-total').text(grandTotal.toFixed(2));
			
			// Change button text and disable
			$(this).text('Bill Calculated').prop('disabled', true).removeClass('btn-outline-dark').addClass('btn-success');
		});

        // Late Evening Discount Toggle
		$('#lateEveningDiscount').change(function(){
			if($(this).is(':checked')){
				// Apply discount - show discounted prices with strikethrough on original
				$('.original-price').addClass('price-strikethrough');
				$('.discounted-price').show();
				
				$('.item-original-total').addClass('price-strikethrough');
				$('.item-discounted-total').show();
				
				$('#total-original').addClass('price-strikethrough');
				$('#total-discounted').show();
			} else {
				// Remove discount - show original prices only
				$('.original-price').removeClass('price-strikethrough');
				$('.discounted-price').hide();
				
				$('.item-original-total').removeClass('price-strikethrough');
				$('.item-discounted-total').hide();
				
				$('#total-original').removeClass('price-strikethrough');
				$('#total-discounted').hide();
			}
			
			// Reset calculate bill if discount changes after calculation
			if($('#sst-section').is(':visible')){
				$('#calculateBill').text('Calculate Bill').prop('disabled', false).removeClass('btn-success').addClass('btn-outline-dark');
				$('#sst-section').slideUp();
			}
		});
    </script>
